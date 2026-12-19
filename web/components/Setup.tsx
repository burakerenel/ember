"use client";

// Who Ember is: the language it grows up in, its name and its gender. Shown once, when a
// newborn Ember is first opened (it waits, hearing nothing, until this is answered), and
// for an older Ember that was never asked. Nothing it has learned is erased by it.

import { useState } from "react";
import type { EmberState, Gender, Language } from "@/lib/types";

const LANGUAGES: { key: Language; label: string; hint: string }[] = [
  { key: "tr", label: "Türkçe", hint: "Türkçe duyar, Türkçe öğrenir" },
  { key: "en", label: "English", hint: "İngilizce duyar, İngilizce öğrenir" },
  { key: "de", label: "Deutsch", hint: "Almanca duyar, Almanca öğrenir" },
];
const GENDERS: { key: Gender | null; label: string }[] = [
  { key: "girl", label: "Kız" },
  { key: "boy", label: "Erkek" },
  { key: null, label: "Belirtme" },
];

export default function Setup({ state, onDone, onLater }: { state: EmberState; onDone: () => void; onLater?: () => void }) {
  const newborn = state.setup.awaiting;
  const [language, setLanguage] = useState<Language | null>(state.setup.language);
  const [name, setName] = useState(state.name ?? "");
  const [gender, setGender] = useState<Gender | null>(state.setup.gender);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  const save = async () => {
    if (!language || busy) return;
    setBusy(true);
    setError("");
    try {
      const r = await fetch("/api/setup", {
        method: "POST",
        headers: { "content-type": "application/json" },
        body: JSON.stringify({ language, name: name.trim() || null, gender }),
      });
      if (!r.ok) throw new Error(String(r.status));
      onDone();
    } catch {
      setError("Kaydedilemedi. Ember'e ulaşılamıyor olabilir, yeniden dene.");
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="setup-back">
      <form
        className="setup"
        role="dialog"
        aria-modal="true"
        aria-labelledby="setup-title"
        onSubmit={(e) => {
          e.preventDefault();
          save();
        }}
      >
        <h2 id="setup-title">{newborn ? "Yeni bir Ember doğdu" : "Ember'i tanımla"}</h2>
        <p className="small">
          {newborn
            ? "Hayata başlamadan önce kim olacağını sen seç. Seçene kadar hiçbir şey duymadan bekler; yaşı seçtiğin an başlar."
            : "Ember'in öğrendikleri ve yaşı korunur. Bundan sonra yalnızca seçtiğin dilde duyar ve öğrenir."}
        </p>

        <fieldset>
          <legend>Hangi dilde büyüsün?</legend>
          <div className="choices">
            {LANGUAGES.map((l) => (
              <button type="button" key={l.key} className={language === l.key ? "choice on" : "choice"}
                aria-pressed={language === l.key} title={l.hint} onClick={() => setLanguage(l.key)}>
                {l.label}
              </button>
            ))}
          </div>
        </fieldset>

        <label>
          <span>Adı</span>
          <input value={name} onChange={(e) => setName(e.target.value)} maxLength={40} placeholder="Örnek: Nova" autoFocus />
        </label>

        <fieldset>
          <legend>Cinsiyeti</legend>
          <div className="choices">
            {GENDERS.map((g) => (
              <button type="button" key={g.label} className={gender === g.key ? "choice on" : "choice"}
                aria-pressed={gender === g.key} onClick={() => setGender(g.key)}>
                {g.label}
              </button>
            ))}
          </div>
        </fieldset>

        {error && <p className="warn">{error}</p>}
        <div className="buttons">
          <button type="submit" disabled={!language || busy}>
            {busy ? "Kaydediliyor…" : newborn ? "Hayata başlat" : "Kaydet"}
          </button>
          {onLater && (
            <button type="button" className="ghost" onClick={onLater}>
              Şimdi değil
            </button>
          )}
        </div>
        {!language && <p className="hint">Devam etmek için bir dil seç.</p>}
      </form>
    </div>
  );
}
