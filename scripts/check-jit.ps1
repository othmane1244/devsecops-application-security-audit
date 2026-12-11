<#
.SYNOPSIS
    Mesure la disponibilite de Jit (DNS + HTTP) et enregistre un JSON horodate.

.DESCRIPTION
    Ce script constate, de maniere reproductible, si les services de Jit
    repondent. Il n'envoie aucune donnee du projet : il se limite a une
    resolution DNS et a une requete HTTP HEAD sur la racine de chaque hote.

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
    pwsh -File scripts/check-jit.ps1

.EXAMPLE
    pwsh -File scripts/check-jit.ps1 -Hosts 'jit.io','platform.jit.io' -TimeoutSeconds 20

.NOTES
    Sortie : reports/jit-disponibilite/jit-disponibilite-<horodatage UTC>.json
    Code de retour : 0 si au moins un hote repond en HTTP, 1 si aucun.
#>
[CmdletBinding()]
param(
    [string[]]$Hosts = @('jit.io', 'www.jit.io', 'platform.jit.io', 'docs.jit.io'),
    [string]$OutputDirectory,
    [int]$TimeoutSeconds = 15
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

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
        $records = Resolve-DnsName -Name $HostName -ErrorAction Stop |
            Where-Object { $_.IPAddress }
        $addresses = @($records | ForEach-Object { $_.IPAddress } | Sort-Object -Unique)

        if ($addresses.Count -eq 0) {
            # Le nom existe mais ne porte aucune adresse A/AAAA.
            return [ordered]@{ statut = 'aucune-adresse'; adresses = @(); detail = 'Reponse DNS sans enregistrement A/AAAA' }
        }
        return [ordered]@{ statut = 'resolu'; adresses = $addresses; detail = $null }
    }
    catch {
        $message = $_.Exception.Message.Trim()
        # Un nom inexistant (NXDOMAIN) est un etat distinct d'une panne de resolveur.
        $statut = if ($message -match 'DNS name does not exist|NXDOMAIN|n.existe pas') { 'nxdomain' } else { 'echec' }
        return [ordered]@{ statut = $statut; adresses = @(); detail = $message }
    }
}

function Test-JitHttp {
    <#  Requete HEAD sur https://<hote>/. Ne suit pas les redirections :
        une redirection est une information a conserver telle quelle. #>
    param([string]$HostName, [int]$Timeout)

    $uri = "https://$HostName/"
    try {
        $response = Invoke-WebRequest -Uri $uri -Method Head -TimeoutSec $Timeout `
            -MaximumRedirection 0 -ErrorAction Stop
        return [ordered]@{
            statut      = 'reponse'
            code        = [int]$response.StatusCode
            redirection = $response.Headers['Location']
            detail      = $null
        }
    }
    catch {
        $exception = $_.Exception

        # Une reponse 3xx/4xx/5xx reste une reponse du service : on la garde.
        $response = $null
        if ($exception.PSObject.Properties['Response']) { $response = $exception.Response }
        if ($response -and $response.PSObject.Properties['StatusCode'] -and $response.StatusCode) {
            $location = $null
            try { $location = $response.Headers['Location'] } catch { $location = $null }
            return [ordered]@{
                statut      = 'reponse'
                code        = [int]$response.StatusCode
                redirection = $location
                detail      = $null
            }
        }

        # Sinon : aucune reponse HTTP. On classe la cause sans l'interpreter.
        $message = $exception.Message.Trim()
        $statut = switch -Regex ($message) {
            'SEC_E_|canal s|secure channel|SSL|TLS|handshake|authentification' { 'echec-tls' }
            'remote name|nom distant|could not be resolved|resolve' { 'dns-non-resolu' }
            'timed out|delai|timeout' { 'delai-depasse' }
            default { 'echec-connexion' }
        }
        return [ordered]@{ statut = $statut; code = $null; redirection = $null; detail = $message }
    }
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
        $dohUri = "https://1.1.1.1/dns-query?name=$hostName&type=A"
        $doh = Invoke-RestMethod -Uri $dohUri -Headers @{ accept = 'application/dns-json' } `
            -TimeoutSec $TimeoutSeconds -ErrorAction Stop
        # Status 0 = succes, 3 = NXDOMAIN (RFC 1035). Une reponse porte
        # « Answer » ou « Authority », jamais les deux : sous Set-StrictMode,
        # il faut tester la presence de la propriete avant de la lire.
        $adresses = @()
        if ($doh.PSObject.Properties['Answer']) {
            $adresses = @($doh.Answer | Where-Object { $_.data } | ForEach-Object { $_.data })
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

if ($reachable.Count -gt 0) {
    Write-Host ''
    Write-Host 'Jit repond : ne pas presenter Jit comme inaccessible sans revoir docs/jit/acces-bloque.md.' -ForegroundColor Yellow
    exit 0
}
exit 1
