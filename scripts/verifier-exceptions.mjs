// Vérifie les échéances des exceptions de .trivyignore.yaml.
//
// Pourquoi ce script existe : Trivy applique déjà les dates — une entrée
// expirée cesse d'être ignorée et le contrôle bloquant échoue (vérifié avec
// Trivy 0.76.0 : date future => code 0, date passée => code 1). Mais cet
// échec arrive **sans préavis**, le jour même. Ce script prévient avant, et
// refuse une exception mal formée.
//
// Il ne remplace pas le contrôle Trivy : il le complète en amont.
//
// Usage :
//   node scripts/verifier-exceptions.mjs <chemin du .trivyignore.yaml> [jours]
//
// Codes de retour :
//   0 = toutes les exceptions sont valides et hors de la fenêtre d'alerte
//   1 = au moins une exception est expirée, ou invalide
//   2 = au moins une exception expire bientôt (avertissement), aucune expirée
//   3 = le fichier est introuvable ou illisible
//
// Sans dépendance : l'analyse YAML se limite au format de ce fichier, dont la
// structure est fixée par Trivy.
import fs from 'node:fs'

const PREAVIS_PAR_DEFAUT = 30

const [, , chemin, joursArg] = process.argv
const preavis = Number.parseInt(joursArg ?? '', 10) || PREAVIS_PAR_DEFAUT

if (!chemin) {
  console.error('Usage : node scripts/verifier-exceptions.mjs <.trivyignore.yaml> [jours]')
  process.exit(3)
}
if (!fs.existsSync(chemin)) {
  console.error(`Fichier introuvable : ${chemin}`)
  process.exit(3)
}

const texte = fs.readFileSync(chemin, 'utf8')

/**
 * Lit les entrées du fichier d'exceptions.
 *
 * Le format est celui de Trivy : des sections de premier niveau
 * (`vulnerabilities:`, `secrets:`, `misconfigurations:`, `licenses:`), chacune
 * contenant une liste d'entrées `- id:` avec des champs indentés.
 */
function lireEntrees(contenu) {
  const entrees = []
  let section = null
  let courante = null

  const pousser = () => {
    if (courante) entrees.push(courante)
    courante = null
  }

  for (const [i, ligneBrute] of contenu.split(/\r?\n/).entries()) {
    const ligne = ligneBrute.replace(/\s+$/, '')
    if (!ligne || /^\s*#/.test(ligne)) continue

    const entete = ligne.match(/^([A-Za-z_]+):\s*$/)
    if (entete) {
      pousser()
      section = entete[1]
      continue
    }

    const debut = ligne.match(/^\s*-\s*id:\s*(.+?)\s*$/)
    if (debut) {
      pousser()
      courante = {
        id: debut[1].replace(/^["']|["']$/g, ''),
        section: section ?? '(inconnue)',
        ligne: i + 1,
        expire: null,
        motif: null,
      }
      continue
    }

    if (!courante) continue

    const expire = ligne.match(/^\s+expired_at:\s*(.+?)\s*$/)
    if (expire) {
      courante.expire = expire[1].replace(/^["']|["']$/g, '')
      continue
    }
    const motif = ligne.match(/^\s+statement:\s*(.+?)\s*$/)
    if (motif) courante.motif = motif[1].replace(/^["']|["']$/g, '')
  }
  pousser()
  return entrees
}

const entrees = lireEntrees(texte)
if (entrees.length === 0) {
  console.error(`Aucune exception lue dans ${chemin} : format inattendu.`)
  process.exit(3)
}

// Comparaison à la journée : l'heure n'a pas de sens pour une échéance.
const aujourdhui = new Date()
aujourdhui.setHours(0, 0, 0, 0)

const expirees = []
const bientot = []
const invalides = []
const sansEcheance = []
const valides = []

for (const e of entrees) {
  if (!e.expire) {
    // Une exception sans échéance est un risque accepté sans fin. Trivy
    // accepte « expired_at » pour toutes les sections, y compris « secrets »
    // (vérifié avec 0.76.0) : l'absence est donc un manque, pas une limite de
    // l'outil. Signalé comme avertissement et non comme échec, pour ne pas
    // bloquer la CI sur une entrée héritée ; à combler à la prochaine revue.
    sansEcheance.push(e)
    continue
  }
  if (!/^\d{4}-\d{2}-\d{2}$/.test(e.expire)) {
    invalides.push({ ...e, raison: `date mal formée : « ${e.expire} » (attendu AAAA-MM-JJ)` })
    continue
  }
  const date = new Date(`${e.expire}T00:00:00Z`)
  if (Number.isNaN(date.getTime())) {
    invalides.push({ ...e, raison: `date invalide : « ${e.expire} »` })
    continue
  }
  if (!e.motif) {
    invalides.push({ ...e, raison: 'aucun motif (statement manquant)' })
    continue
  }

  const jours = Math.round((date - aujourdhui) / 86400000)
  if (jours < 0) expirees.push({ ...e, jours })
  else if (jours <= preavis) bientot.push({ ...e, jours })
  else valides.push({ ...e, jours })
}

const ligne = (e, suffixe) =>
  `  ${e.id.padEnd(22)} ${String(e.expire).padEnd(12)} ${suffixe}  [${e.section}, ligne ${e.ligne}]`

console.log(`Exceptions lues dans ${chemin} : ${entrees.length}`)
console.log(`Fenêtre d'alerte : ${preavis} jours\n`)

if (sansEcheance.length) {
  console.log(`SANS ÉCHÉANCE (${sansEcheance.length}) — à dater à la prochaine revue :`)
  for (const e of sansEcheance) {
    console.log(`  ${e.id.padEnd(22)} aucune date  [${e.section}, ligne ${e.ligne}]`)
  }
  console.log('')
}
if (invalides.length) {
  console.log(`INVALIDES (${invalides.length}) — à corriger :`)
  for (const e of invalides) console.log(`  ${e.id.padEnd(22)} ${e.raison}  [${e.section}, ligne ${e.ligne}]`)
  console.log('')
}
if (expirees.length) {
  console.log(`EXPIRÉES (${expirees.length}) — Trivy ne les ignore plus, le contrôle bloquant échoue :`)
  for (const e of expirees) console.log(ligne(e, `expirée depuis ${Math.abs(e.jours)} j`))
  console.log('')
}
if (bientot.length) {
  console.log(`BIENTÔT EXPIRÉES (${bientot.length}) — à revoir avant l'échéance :`)
  for (const e of bientot) console.log(ligne(e, `dans ${e.jours} j`))
  console.log('')
}
if (valides.length) {
  console.log(`VALIDES (${valides.length}) — échéance au-delà de la fenêtre d'alerte.\n`)
}

if (invalides.length || expirees.length) {
  console.error(
    'ÉCHEC : une exception expirée ou mal formée est un risque accepté qui ' +
      'a cessé d\'être suivi. Corriger la vulnérabilité, ou prolonger ' +
      'l\'exception avec un motif daté.'
  )
  process.exit(1)
}
if (bientot.length || sansEcheance.length) {
  const messages = []
  if (bientot.length) messages.push(`${bientot.length} exception(s) arrivent à échéance`)
  if (sansEcheance.length) messages.push(`${sansEcheance.length} sans date`)
  console.warn(
    `AVERTISSEMENT : ${messages.join(', ')}. ` +
      'Les revoir maintenant évite un échec de CI le jour J.'
  )
  process.exit(2)
}
console.log('OK : toutes les exceptions sont motivées, datées et en cours de validité.')
process.exit(0)
