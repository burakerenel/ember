"use client";

// The birth shortcut: give a new Ember an identity and grow it to an age (1-18).
// Step 1: who it is. Step 2: how old and what else it should know. Then the
// run starts and this panel shows it growing until it is done.

import { useState } from "react";
import type { EmberState } from "@/lib/types";

const AGES = Array.from({ length: 18 }, (_, i) => i + 1);

export default function BirthForm({ state, onClose }: { state: EmberState | null; onClose: () => void }) {
  const [step, setStep] = useState(1);
  const [form, setForm] = useState({
    name: "",
    gender: "",
    birthplace: "",
    father: "",
    mother: "",
    age: 4,
    minutes: "",
    facts: "",
  });
  const [error, setError] = useState("");
  const [started, setStarted] = useState(false);
  const set = (k: keyof typeof form) => (e: { target: { value: string } }) =>
    setForm((f) => ({ ...f, [k]: k === "age" ? Number(e.target.value) : e.target.value }));
  const auto = Math.round((60 + 25 * form.age) / 6) / 10; // minutes, same rule as the server

  const start = async () => {
    setError("");
    const r = await fetch("/api/birth", {
      method: "POST",
      headers: { "content-type": "application/json" },
      body: JSON.stringify({ ...form, minutes: form.minutes ? Number(form.minutes) : null }),
    }).catch(() => null);
    if (!r || !r.ok) {
      const err = r ? await r.json().catch(() => ({})) : {};
      setError(err.error ?? "Başlatılamadı.");
      return;
    }
    setStarted(true);
  };

  const birth = state?.birth;
  const done = started && !birth;

  return (
    <div className="modal" role="dialog" aria-label="Doğum">
      <div className="sheet">
        {!started && step === 1 && (
          <>
            <h2>Kim olacak?</h2>
            <label>
              Adı
              <input value={form.name} onChange={set("name")} placeholder="ör. Brok" autoFocus />
            </label>
            <label>
              Cinsiyeti
              <select value={form.gender} onChange={set("gender")}>
                <option value="">Belirtme</option>
                <option value="kız">Kız</option>
                <option value="erkek">Erkek</option>
              </select>
            </label>
            <label>
              Doğduğu yer
              <input value={form.birthplace} onChange={set("birthplace")} placeholder="ör. İzmir" />
            </label>
            <label>
              Babasının adı
              <input value={form.father} onChange={set("father")} />
            </label>
            <label>
              Annesinin adı
              <input value={form.mother} onChange={set("mother")} />
            </label>
            <div className="buttons">
              <button className="ghost" onClick={onClose}>
                Vazgeç
              </button>
              <button onClick={() => setStep(2)}>İleri</button>
            </div>
          </>
        )}

        {!started && step === 2 && (
          <>
            <h2>Kaç yaşına kadar büyüsün?</h2>
            <label>
              Yaş
              <select value={form.age} onChange={set("age")}>
                {AGES.map((a) => (
                  <option key={a} value={a}>
                    {a}
                  </option>
                ))}
              </select>
            </label>
            <label>
              Süre (dakika)
              <input value={form.minutes} onChange={set("minutes")} placeholder={`otomatik: ${auto}`} inputMode="decimal" />
            </label>
            <label>
              Bilmesini istediğin başka şeyler (her satıra bir tane)
              <textarea rows={4} value={form.facts} onChange={set("facts")} placeholder="Kedisinin adı Pamuk." />
            </label>
            <p className="small">
              O yaşa kadar sayma, toplama, çarpım tablosu, biyoloji, tarih ve gündelik hayat bilgileri sırayla
              öğretilir. Kısa sürede dil tam oturmaz: kimliğini ve sık gördüklerini daha çok ezberden söyler.
              Mevcut Ember'in yerine yeni bir Ember doğar.
            </p>
            {error && <p className="warn">{error}</p>}
            <div className="buttons">
              <button className="ghost" onClick={() => setStep(1)}>
                Geri
              </button>
              <button onClick={start}>Doğsun</button>
            </div>
          </>
        )}

        {started && (
          <>
            <h2>{done ? `${state?.name ?? "Ember"} ${state?.age.years ?? form.age} yaşında` : "Doğuyor ve büyüyor"}</h2>
            <div className="progress">
              <span style={{ width: `${Math.round((done ? 1 : birth?.progress ?? 0) * 100)}%` }} />
            </div>
            <p className="small">
              {done
                ? "Hazır. Ona adını, ailesini ya da bir hesabı sorabilirsin."
                : `${birth?.phase ?? "başlıyor"} · ${state?.age.years ?? 0} yaş · ${Math.round(
                    (birth?.progress ?? 0) * 100,
                  )}%${birth?.loss != null ? ` · hata ${birth.loss.toFixed(2)}` : ""}`}
            </p>
            <div className="buttons">
              <button onClick={onClose}>{done ? "Kapat" : "Arka planda devam etsin"}</button>
            </div>
          </>
        )}
      </div>
    </div>
  );
}
