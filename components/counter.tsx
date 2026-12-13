"use client";

import { useEffect, useState } from "react";

type Elapsed = {
  days: number;
  hours: number;
  minutes: number;
  seconds: number;
};

function getElapsed(startDate: string): Elapsed {
  const diff = Date.now() - new Date(startDate).getTime();
  const days = Math.floor(diff / 86_400_000);
  const hours = Math.floor((diff / 3_600_000) % 24);
  const minutes = Math.floor((diff / 60_000) % 60);
  const seconds = Math.floor((diff / 1_000) % 60);
  return { days, hours, minutes, seconds };
}

const EMPTY: Elapsed = { days: 0, hours: 0, minutes: 0, seconds: 0 };

export default function Counter({ startDate }: { startDate: string }) {
  const [elapsed, setElapsed] = useState<Elapsed>(EMPTY);

  useEffect(() => {
    const tick = () => setElapsed(getElapsed(startDate));
    tick();
    const timer = window.setInterval(tick, 1000);
    return () => window.clearInterval(timer);
  }, [startDate]);

  return (
    <div className="time">
      <span>这是我们一起走过的</span>
      <b>{elapsed.days}天</b>
      <b>{elapsed.hours}时</b>
      <b>{elapsed.minutes}分</b>
      <b>{String(elapsed.seconds).padStart(2, "0")}秒</b>
    </div>
  );
}
