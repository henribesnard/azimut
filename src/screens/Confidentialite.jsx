import { AppBar, Pad } from '../components';
import { C } from '../data';

export default function Confidentialite() {
  const sec = (ic, t, body) => (
    <div key={t} style={{ padding: 16, borderRadius: 18, background: C.surf, border: '1px solid ' + C.line }}>
      <div style={{ display: 'flex', alignItems: 'center', gap: 10, marginBottom: 8 }}>
        <span style={{ fontSize: 18 }}>{ic}</span>
        <span style={{ fontSize: 15, fontWeight: 800, color: C.ink }}>{t}</span>
      </div>
      {typeof body === 'string'
        ? <p style={{ margin: 0, fontSize: 13.5, lineHeight: 1.55, color: '#4a544f' }}>{body}</p>
        : body}
    </div>
  );

  const crit = [
    'Le vote a un effet concret et compréhensible sur la vie quotidienne.',
    'Les groupes se sont réellement divisés — le vote est clivant, pas unanime.',
    'Le sujet recoupe l\u2019un des 6 axes de votre profil de valeurs.',
    'La reformulation reste fidèle au texte et présente les deux camps.',
  ];

  return (
    <Pad>
      <AppBar title="Confidentialité & méthode" back />
      <div style={{ padding: '4px 20px 0', display: 'flex', flexDirection: 'column', gap: 13 }}>
        <p style={{ margin: '0 2px 4px', fontSize: 14.5, lineHeight: 1.5, color: '#56615b' }}>
          Azimut touche à des opinions politiques — des données sensibles. Voici nos engagements, en clair.
        </p>
        {sec('\uD83E\uDDE9', 'Données sensibles', 'Vos réponses aux enjeux révèlent des opinions politiques. La loi les protège particulièrement. Nous ne les vendons jamais et ne les partageons avec personne.')}
        {sec('\uD83D\uDCF1', 'Profil calculé en local', 'Votre boussole est calculée sur votre appareil. Vos réponses brutes n\u2019ont pas besoin de quitter votre téléphone pour que l\u2019app fonctionne.')}
        {sec('\uD83C\uDDEA\uD83C\uDDFA', 'Hébergement souverain', 'Les données strictement nécessaires sont hébergées en Europe, chez un prestataire soumis au droit européen. Pas de transfert hors UE.')}
        {sec('\u2696\uFE0F', 'Comment Azimut choisit les votes', (
          <div>
            <p style={{ margin: '0 0 10px', fontSize: 13.5, lineHeight: 1.55, color: '#4a544f' }}>
              Chaque semaine, une poignée de votes est mise en avant selon des critères transparents :
            </p>
            <div style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
              {crit.map((t, i) => (
                <div key={i} style={{ display: 'flex', gap: 9, alignItems: 'flex-start' }}>
                  <span style={{ flexShrink: 0, width: 20, height: 20, borderRadius: '50%', background: C.teal + '18', color: C.teal, fontSize: 11, fontWeight: 800, display: 'flex', alignItems: 'center', justifyContent: 'center' }}>{i + 1}</span>
                  <span style={{ fontSize: 13, lineHeight: 1.45, color: '#4a544f' }}>{t}</span>
                </div>
              ))}
            </div>
          </div>
        ))}
        <p style={{ textAlign: 'center', fontSize: 12, color: C.muted, padding: '8px 16px 0', lineHeight: 1.5 }}>
          Données entièrement fictives, à des fins de démonstration.
        </p>
      </div>
    </Pad>
  );
}
