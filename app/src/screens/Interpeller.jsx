import { AppBar, Pad, Avatar, GroupChip, PrimaryButton } from '../components';
import { C } from '../data';
import { useApp } from '../context';

export default function Interpeller() {
  const { state, setInterpelMode, back, deputy } = useApp();
  const mode = state.interpelMode;

  const seg = (k, label) => (
    <button key={k} onClick={() => setInterpelMode(k)} style={{ flex: 1, padding: 9, borderRadius: 10, border: 'none', cursor: 'pointer', fontFamily: 'Hanken Grotesk', fontSize: 13.5, fontWeight: 700, background: mode === k ? '#fff' : 'transparent', color: mode === k ? C.teal : C.muted, boxShadow: mode === k ? '0 2px 6px rgba(20,40,38,.1)' : 'none' }}>
      {label}
    </button>
  );

  const msg = mode === 'mail'
    ? 'Madame la Députée,\n\nEn tant qu\u2019habitante de la 2ᵉ circonscription du Val-Fleuri, je souhaitais réagir au vote sur l\u2019avancement de la neutralité carbone à 2040, sur lequel nos positions divergent.\n\nL\u2019urgence climatique me paraît justifier un calendrier plus ambitieux. J\u2019aimerais comprendre les raisons de votre vote et connaître vos propositions sur ce sujet.\n\nBien à vous,\nCamille'
    : '.@HeleneMarchand sur le climat, nos positions divergent : je soutiens un objectif de neutralité carbone dès 2040. Pouvez-vous expliquer votre vote et vos propositions ? #ValFleuri #Azimut';

  return (
    <Pad>
      <AppBar title="Interpeller" back />
      <div style={{ padding: '4px 20px 0' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 12, padding: '12px 14px', borderRadius: 15, background: C.surf, border: '1px solid ' + C.line }}>
          <Avatar name={deputy.name} group={deputy.group} size={40} />
          <div style={{ flex: 1 }}>
            <div style={{ fontSize: 11, color: C.muted, fontWeight: 600 }}>Destinataire</div>
            <div style={{ fontSize: 15, fontWeight: 800, color: C.ink }}>{deputy.name}</div>
          </div>
          <GroupChip group={deputy.group} sm />
        </div>

        <div style={{ display: 'flex', gap: 4, padding: 4, borderRadius: 13, background: C.soft, marginTop: 14 }}>
          {seg('mail', '\u2709 E-mail')}
          {seg('post', '\uD83D\uDCAC Post public')}
        </div>

        <div style={{ fontSize: 12.5, fontWeight: 700, color: C.muted, margin: '18px 2px 8px' }}>Votre message — modifiable</div>
        <textarea defaultValue={msg} key={mode} style={{ width: '100%', minHeight: mode === 'mail' ? 230 : 130, padding: 15, borderRadius: 16, border: '1.5px solid ' + C.line, background: C.surf, fontFamily: 'Hanken Grotesk', fontSize: 14, lineHeight: 1.5, color: '#33403c', resize: 'vertical', outline: 'none', boxSizing: 'border-box' }} />
        <div style={{ marginTop: 8, fontSize: 11.5, color: C.muted, display: 'flex', alignItems: 'center', gap: 6 }}>
          {'\u24D8'} {mode === 'mail' ? 'Un brouillon s\u2019ouvrira dans votre messagerie. Rien n\u2019est envoyé sans vous.' : 'Le texte sera copié, prêt à publier où vous voulez.'}
        </div>
        <div style={{ marginTop: 18 }}>
          <PrimaryButton label={mode === 'mail' ? 'Ouvrir dans ma messagerie' : 'Copier le post'} onClick={back} amber />
        </div>
      </div>
    </Pad>
  );
}
