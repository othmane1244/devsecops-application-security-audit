<#
.SYNOPSIS
    Mesure la disponibilite de Jit (DNS + HTTP) et enregistre un JSON horodate.

.DESCRIPTION
    Ce script constate, de maniere reproductible, si les services de Jit
    repondent. Il n'envoie aucune donnee du projet. Il effectue uniquement :
      - une resolution DNS de chaque hote ;
      - une requete HTTP HEAD sur la racine de chaque hote qui resout ;
      - une requete DNS sur HTTPS vers le resolveur public Cloudflare
        (1.1.1.1), qui recoit donc les noms interroges, et rien d'autre.

    Pour chaque hote il releve :
      - la resolution DNS (adresses A/AAAA, ou le code d'echec) ;
      - la reponse HTTP (code de statut, ou la categorie d'erreur) ;
      - le detail technique de l'erreur, qui distingue un nom inexistant
        (NXDOMAIN) d'un echec de poignee de main TLS.

    Cette distinction est le point important : un nom qui ne resout pas et un
    nom qui resout mais refuse TLS sont deux etats differents, a ne pas
    confondre dans le dossier d'audit.

    Le script n'interprete pas le resultat et ne conclut rien sur la cause
    (panne, arret du service, filtrage reseau). Il produit une mesure datee ;
    l'interpretation reste dans docs/jit/acces-bloque.md.

.PARAMETER Hosts
    Hotes a tester. Par defaut les quatre noms utilises par l'audit.

.PARAMETER OutputDirectory
    Dossier de sortie du rapport JSON. Par defaut reports/jit-disponibilite/.

.PARAMETER TimeoutSeconds
    Delai maximal par requete HTTP, en secondes. Par defaut 15.

.EXAMPLE
    powershell -File scripts/check-jit.ps1

.EXAMPLE
    powershell -File scripts/check-jit.ps1 -Hosts jit.io,platform.jit.io -TimeoutSeconds 20

    Avec « -File », PowerShell transmet « jit.io,platform.jit.io » comme une
    seule chaine ; le script la redecoupe sur les virgules.

.NOTES
    Sortie : reports/jit-disponibilite/jit-disponibilite-<horodatage UTC>.json
    Codes de retour :
      0 = au moins un hote repond en HTTP ;
      1 = mesure faite, aucun hote ne repond (resultat valide) ;
      2 = aucune mesure produite (erreur du script).
    Teste sous Windows PowerShell 5.1.
#>
[CmdletBinding()]
param(
    [string[]]$Hosts = @('jit.io', 'www.jit.io', 'platform.jit.io', 'docs.jit.io'),
    [string]$OutputDirectory,
    [int]$TimeoutSeconds = 15
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

# Appele par « powershell -File script.ps1 -Hosts a,b », PowerShell ne decoupe
# pas la liste : tout arrive comme une seule chaine « a,b ». On redecoupe donc
# sur la virgule, sinon un nom d'hote invente se retrouverait dans la preuve.
$Hosts = @(
    $Hosts |
        ForEach-Object { $_ -split ',' } |
        ForEach-Object { $_.Trim() } |
        Where-Object { $_ }
)
if ($Hosts.Count -eq 0) {
    throw 'Aucun hote a tester : le parametre -Hosts est vide.'
}

# Racine du depot = dossier parent de scripts/, afin que le script fonctionne
# quel que soit le repertoire courant.
$repoRoot = Split-Path -Parent $PSScriptRoot
if (-not $OutputDirectory) {
    $OutputDirectory = Join-Path $repoRoot 'reports/jit-disponibilite'
}

function Test-JitDns {
    <#  Resolution DNS d'un hote. Renvoie un objet : statut, adresses, detail. #>
    param([string]$HostName)

    try {
        $records = @(Resolve-DnsName -Name $HostName -ErrorAction Stop)

        # Une reponse DNS melange plusieurs types : A (1), AAAA (28) et CNAME (5).
        # Un CNAME ne porte pas de propriete « IPAddress » : sous Set-StrictMode,
        # la lire directement leve une erreur, et un hote vivant mais derriere un
        # CNAME serait alors enregistre comme injoignable. On teste donc la
        # presence de la propriete avant de la lire.
        $addresses = @(
            $records |
                Where-Object { $_.PSObject.Properties['IPAddress'] -and $_.IPAddress } |
                ForEach-Object { $_.IPAddress } |
                Sort-Object -Unique
        )
        # Les CNAME sont conserves a part : ils expliquent la chaine de resolution.
        $aliases = @(
            $records |
                Where-Object { $_.PSObject.Properties['NameHost'] -and $_.NameHost } |
                ForEach-Object { $_.NameHost } |
                Sort-Object -Unique
        )

        if ($addresses.Count -eq 0) {
            # Le nom existe mais ne porte aucune adresse A/AAAA.
            return [ordered]@{
                statut   = 'aucune-adresse'
                adresses = @()
                alias    = $aliases
                detail   = 'Reponse DNS sans enregistrement A/AAAA'
            }
        }
        return [ordered]@{ statut = 'resolu'; adresses = $addresses; alias = $aliases; detail = $null }
    }
    catch {
        $message = $_.Exception.Message.Trim()
        # NXDOMAIN (nom inexistant) est un etat distinct d'une panne de resolveur.
        # On s'appuie sur FullyQualifiedErrorId, independant de la langue du
        # systeme : les messages d'erreur, eux, sont traduits.
        $errorId = [string]$_.FullyQualifiedErrorId
        $statut = if ($errorId -match 'DNS_ERROR_RCODE_NAME_ERROR') {
            'nxdomain'
        }
        elseif ($message -match 'DNS name does not exist|NXDOMAIN') {
            'nxdomain'
        }
        else {
            'echec'
        }
        return [ordered]@{ statut = $statut; adresses = @(); alias = @(); detail = $message; code_erreur = $errorId }
    }
}

function Test-JitHttp {
    <#  Requete HEAD sur https://<hote>/. Ne suit pas les redirections :
        une redirection est une information a conserver telle quelle. #>
    param([string]$HostName, [int]$Timeout)

    $uri = "https://$HostName/"
    $response = $null
    try {
        # HttpWebRequest plutot qu'Invoke-WebRequest : sous Windows PowerShell
        # 5.1, « Invoke-WebRequest -MaximumRedirection 0 » leve une
        # InvalidOperationException **sans** objet Response des que le serveur
        # redirige. Un hote qui repond « 301 » serait alors enregistre comme
        # injoignable. Ici la redirection est conservee telle quelle, avec son
        # code et son en-tete Location.
        $request = [System.Net.HttpWebRequest]::Create($uri)
        $request.Method = 'HEAD'
        $request.AllowAutoRedirect = $false
        $request.Timeout = $Timeout * 1000
        $request.UserAgent = 'audit-devsecops/check-jit'

        $response = $request.GetResponse()
        return [ordered]@{
            statut      = 'reponse'
            code        = [int]$response.StatusCode
            redirection = $response.Headers['Location']
            detail      = $null
            statut_web  = $null
        }
    }
    catch {
        $exception = $_.Exception

        # PowerShell encapsule l'erreur d'un appel .NET dans une
        # MethodInvocationException : la WebException, qui porte « Status » et
        # « Response », se trouve alors dans InnerException. Sans ce
        # deballage, la classification retomberait sur les messages traduits.
        while ($exception -and -not $exception.PSObject.Properties['Status'] -and $exception.InnerException) {
            $exception = $exception.InnerException
        }

        # Une reponse 4xx/5xx reste une reponse du service : on la garde.
        # WebException porte alors la reponse du serveur.
        $errorResponse = $null
        if ($exception.PSObject.Properties['Response']) { $errorResponse = $exception.Response }
        if ($errorResponse -and $errorResponse.PSObject.Properties['StatusCode'] -and $errorResponse.StatusCode) {
            $location = $null
            try { $location = $errorResponse.Headers['Location'] } catch { $location = $null }
            $code = [int]$errorResponse.StatusCode
            try { $errorResponse.Close() } catch { }
            return [ordered]@{
                statut      = 'reponse'
                code        = $code
                redirection = $location
                detail      = $null
                statut_web  = $null
            }
        }

        # Sinon : aucune reponse HTTP. On classe la cause sans l'interpreter.
        #
        # La classification s'appuie sur l'enumeration WebException.Status, qui
        # ne depend pas de la langue du systeme. Les messages d'erreur Windows
        # sont traduits : s'y fier rendrait le resultat different selon le poste,
        # alors que la distinction « nom inexistant » / « echec TLS » est
        # justement le point que ce script doit etablir.
        $message = $exception.Message.Trim()
        $webStatus = $null
        if ($exception.PSObject.Properties['Status'] -and $exception.Status) {
            $webStatus = [string]$exception.Status
        }

        $statut = switch ($webStatus) {
            'NameResolutionFailure' { 'dns-non-resolu' }
            'SecureChannelFailure'  { 'echec-tls' }
            'TrustFailure'          { 'echec-tls' }
            'Timeout'               { 'delai-depasse' }
            'ConnectFailure'        { 'echec-connexion' }
            default {
                # Repli par motif si WebException.Status est absent (certaines
                # erreurs ne sont pas des WebException). Premier motif retenu.
                if ($message -match 'SEC_E_|canal s|secure channel|SSL|TLS|handshake') { 'echec-tls' }
                elseif ($message -match 'remote name|nom distant|could not be resolved') { 'dns-non-resolu' }
                elseif ($message -match 'timed out|d.lai|timeout') { 'delai-depasse' }
                else { 'echec-connexion' }
            }
        }

        return [ordered]@{
            statut            = $statut
            code              = $null
            redirection       = $null
            detail            = $message
            statut_web        = $webStatus
        }
    }
    finally {
        # Liberer la connexion : sans Close(), elle reste ouverte jusqu'au
        # ramasse-miettes et peut bloquer les requetes suivantes.
        if ($response) { try { $response.Close() } catch { } }
    }
}

# Toute erreur non rattrapee sort avec le code 2, afin de ne jamais etre
# confondue avec « mesure faite, aucun hote ne repond » (code 1).
trap {
    Write-Host ''
    Write-Host "Echec du script : $($_.Exception.Message)" -ForegroundColor Red
    Write-Host 'Aucune mesure produite (code 2). Ne pas en conclure que Jit est inaccessible.' -ForegroundColor Red
    exit 2
}

$startedAt = (Get-Date).ToUniversalTime()
$horodatageIso = $startedAt.ToString('yyyy-MM-ddTHH:mm:ssZ')
$horodatageLisible = $startedAt.ToString('yyyy-MM-dd HH:mm:ss')
Write-Host "Mesure de disponibilite de Jit - $horodatageLisible UTC" -ForegroundColor Cyan
Write-Host ''

$measures = foreach ($hostName in $Hosts) {
    $dns = Test-JitDns -HostName $hostName
    # Inutile d'ouvrir une connexion si le nom ne resout pas.
    $http = if ($dns.statut -eq 'resolu') {
        Test-JitHttp -HostName $hostName -Timeout $TimeoutSeconds
    }
    else {
        [ordered]@{ statut = 'non-tente'; code = $null; redirection = $null; detail = 'DNS non resolu' }
    }

    $joignable = ($http.statut -eq 'reponse')
    $couleur = if ($joignable) { 'Green' } else { 'Yellow' }
    $resumeHttp = if ($http.code) { "HTTP $($http.code)" } else { $http.statut }
    $resumeDns = if ($dns.adresses.Count -gt 0) { $dns.adresses -join ',' } else { $dns.statut }
    Write-Host ("  {0,-18} DNS={1,-18} {2}" -f $hostName, $resumeDns, $resumeHttp) -ForegroundColor $couleur

    [ordered]@{
        hote      = $hostName
        joignable = $joignable
        dns       = $dns
        http      = $http
    }
}

$measures = @($measures)
$reachable = @($measures | Where-Object { $_.joignable })

# Contre-verification avec un resolveur public (Cloudflare, DNS sur HTTPS).
# But : distinguer un filtrage du reseau local d'une absence reelle du nom
# dans la zone. Sans cette etape, un NXDOMAIN local ne prouve rien.
$controleResolveurPublic = foreach ($hostName in $Hosts) {
    try {
        # Nom encode : un nom d'hote inattendu ne doit pas alterer l'URL.
        $nomEncode = [uri]::EscapeDataString($hostName)
        $dohUri = "https://1.1.1.1/dns-query?name=$nomEncode&type=A"
        $doh = Invoke-RestMethod -Uri $dohUri -Headers @{ accept = 'application/dns-json' } `
            -TimeoutSec $TimeoutSeconds -ErrorAction Stop
        # Status 0 = succes, 3 = NXDOMAIN (RFC 1035). Une reponse porte
        # « Answer » ou « Authority », jamais les deux : sous Set-StrictMode,
        # il faut tester la presence de la propriete avant de la lire.
        # type 1 = A, 5 = CNAME, 28 = AAAA. Sans ce filtre, la cible d'un CNAME
        # serait listee comme une adresse, ce que le resolveur local ne fait pas :
        # les deux colonnes du rapport ne seraient plus comparables.
        $adresses = @()
        $alias = @()
        if ($doh.PSObject.Properties['Answer']) {
            $reponses = @($doh.Answer | Where-Object { $_.data })
            $adresses = @($reponses | Where-Object { $_.type -eq 1 -or $_.type -eq 28 } | ForEach-Object { $_.data })
            $alias = @($reponses | Where-Object { $_.type -eq 5 } | ForEach-Object { $_.data })
        }
        $autorite = @()
        if ($doh.PSObject.Properties['Authority']) {
            $autorite = @($doh.Authority | Where-Object { $_.data } | ForEach-Object { $_.data })
        }
        [ordered]@{
            hote         = $hostName
            statut_code  = $doh.Status
            statut       = switch ([int]$doh.Status) { 0 { 'resolu' } 3 { 'nxdomain' } default { "code-$($doh.Status)" } }
            adresses     = $adresses
            alias        = $alias
            autorite     = $autorite
        }
    }
    catch {
        [ordered]@{
            hote        = $hostName
            statut_code = $null
            statut      = 'echec-requete'
            adresses    = @()
            autorite    = @()
            detail      = $_.Exception.Message.Trim()
        }
    }
}
$controleResolveurPublic = @($controleResolveurPublic)

$report = [ordered]@{
    outil       = 'scripts/check-jit.ps1'
    objet       = 'Mesure de disponibilite des services Jit (DNS et HTTP)'
    horodatage  = $startedAt.ToString('yyyy-MM-ddTHH:mm:ssZ')
    # Le resolveur utilise fait partie de la preuve : un resultat DNS n'a de
    # sens qu'avec le resolveur qui l'a produit.
    environnement = [ordered]@{
        systeme          = [string]([System.Environment]::OSVersion.VersionString)
        powershell       = $PSVersionTable.PSVersion.ToString()
        resolveurs_dns   = @(
            Get-DnsClientServerAddress -AddressFamily IPv4 -ErrorAction SilentlyContinue |
                Where-Object { $_.ServerAddresses } |
                ForEach-Object { $_.ServerAddresses } |
                Sort-Object -Unique
        )
        delai_http_s     = $TimeoutSeconds
    }
    hotes_testes = @($Hosts)
    mesures      = $measures
    controle_resolveur_public = [ordered]@{
        resolveur = 'Cloudflare 1.1.1.1 (DNS sur HTTPS)'
        objet     = 'Verifier que le constat DNS ne vient pas du reseau local'
        resultats = $controleResolveurPublic
    }
    synthese     = [ordered]@{
        testes    = $measures.Count
        joignables = $reachable.Count
        # Formulation volontairement descriptive : le script constate, il ne
        # conclut pas sur la cause de l'indisponibilite.
        constat   = if ($reachable.Count -eq 0) {
            'Aucun hote Jit ne repond en HTTP au moment de la mesure.'
        }
        else {
            $listeJoignables = ($reachable | ForEach-Object { $_.hote }) -join ', '
            "$($reachable.Count) hote(s) Jit repondent en HTTP : $listeJoignables."
        }
    }
}

if (-not (Test-Path $OutputDirectory)) {
    New-Item -ItemType Directory -Path $OutputDirectory -Force | Out-Null
}
$horodatageFichier = $startedAt.ToString('yyyyMMdd-HHmmss')
$fileName = "jit-disponibilite-$horodatageFichier" + "Z.json"
$outputPath = Join-Path $OutputDirectory $fileName
# UTF-8 sans BOM : « Out-File -Encoding utf8 » ajoute un BOM sous
# Windows PowerShell 5.1, que les analyseurs JSON stricts refusent. Les autres
# rapports du dépôt commencent par « { » : on garde la même convention.
$json = $report | ConvertTo-Json -Depth 8
# Chemin absolu : .NET n'utilise pas le repertoire courant de PowerShell.
# -OutputDirectory peut etre relatif, d'ou la resolution explicite.
$absolutePath = if ([System.IO.Path]::IsPathRooted($outputPath)) {
    $outputPath
}
else {
    Join-Path (Get-Location).ProviderPath $outputPath
}
$absolutePath = [System.IO.Path]::GetFullPath($absolutePath)
[System.IO.File]::WriteAllText($absolutePath, $json, (New-Object System.Text.UTF8Encoding($false)))

Write-Host ''
Write-Host 'Contre-verification (Cloudflare 1.1.1.1, DNS sur HTTPS) :'
foreach ($c in $controleResolveurPublic) {
    $detailPublic = if ($c.adresses.Count -gt 0) { $c.adresses -join ',' } else { $c.statut }
    Write-Host ("  {0,-18} {1}" -f $c.hote, $detailPublic)
}

Write-Host ''
Write-Host $report.synthese.constat
Write-Host "Rapport : $outputPath"

# Codes de retour, distincts a dessein :
#   0 = au moins un hote repond ;
#   1 = mesure faite, aucun hote ne repond (resultat valide, pas une panne) ;
#   2 = le script n'a pas pu produire de mesure (voir le piege ci-dessous).
# Sans cette distinction, un plantage serait lu comme « Jit est inaccessible ».
if ($reachable.Count -gt 0) {
    Write-Host ''
    Write-Host 'Jit repond : ne pas presenter Jit comme inaccessible sans revoir docs/jit/acces-bloque.md.' -ForegroundColor Yellow
    exit 0
}
exit 1
