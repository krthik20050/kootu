"use client";

import { useState } from "react";
import { IndianRupee } from "lucide-react";
import s from "./home.module.css";

export function divideFare(value: string, people: number) {
  if (!/^[0-9]{1,5}(\.[0-9]{1,2})?$/.test(value) || !Number.isInteger(people) || people < 2 || people > 4) return null;
  const paise = Math.round(Number(value) * 100);
  if (paise < people) return null;
  return Array.from({ length: people }, (_, i) => Math.floor(paise / people) + Number(i < paise % people));
}

export function Fare({ total }: { total?: number }) {
  const [value, setValue] = useState("");
  const [count, setCount] = useState(2);
  const shares = divideFare(value, total ?? count);
  return <div className={s.section}>
    <h1>Split the fare</h1>
    <p>Enter the full price quoted at the taxi counter, including any extras.</p>
    <label className={s.money}><IndianRupee size={23}/><input aria-label="Total fare in rupees" inputMode="decimal"
      placeholder="Total fare" value={value} maxLength={8} onChange={e => setValue(e.target.value)} /></label>
    {total ? <p>Sharing between {total} people in this group.</p> :
      <div className={s.buttons}>{[2, 3, 4].map(n => <button key={n} aria-pressed={count === n} onClick={() => setCount(n)}>{n} people</button>)}</div>}
    <div aria-live="polite">
      {shares ? shares.map((amount, index) => <div className={s.line} key={index}>
        <span>Passenger {index + 1}</span><strong>₹{(amount / 100).toFixed(2)}</strong>
      </div>) : value && <p>Enter a positive fare with up to two decimal places.</p>}
    </div>
    <small>Equal shares per person. Agree on the amount together and pay the taxi provider directly. Kootu takes no payment.</small>
  </div>;
}
