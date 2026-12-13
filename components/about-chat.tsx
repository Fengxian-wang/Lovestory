"use client";

import { useEffect, useRef, useState } from "react";

type ChatMessage = {
  id: number;
  role: "bot" | "human";
  text: string;
};

type Script = {
  title: string;
  background: string;
  intro: string[];
  choiceYes: string;
  choiceNo: string;
  afterYes: string[];
  afterYesMore: string[];
  afterYesEnd: string[];
  goodbye: string;
};

type ActionSet = "intro" | "more" | "end" | "goodbye" | null;

const sleep = (ms: number) => new Promise((resolve) => setTimeout(resolve, ms));

export default function AboutChat({ script }: { script: Script }) {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [actions, setActions] = useState<ActionSet>(null);
  const [busy, setBusy] = useState(true);
  const nextId = useRef(1);
  const alive = useRef(true);

  function add(role: ChatMessage["role"], text: string) {
    if (!alive.current) return;
    setMessages((prev) => [
      ...prev,
      { id: nextId.current++, role, text },
    ]);
  }

  async function runSequence(lines: string[], gap = 850) {
    setBusy(true);
    setActions(null);
    for (const line of lines) {
      await sleep(gap);
      add("bot", line);
    }
    if (alive.current) setBusy(false);
  }

  useEffect(() => {
    alive.current = true;
    (async () => {
      for (const line of script.intro) {
        await sleep(600);
        add("bot", line);
      }
      if (alive.current) {
        setBusy(false);
        setActions("intro");
      }
    })();
    return () => {
      alive.current = false;
    };
  }, [script.intro]);

  async function chooseYes() {
    add("human", script.choiceYes);
    await runSequence(script.afterYes);
    if (alive.current) setActions("more");
  }

  function chooseNo() {
    add("human", script.choiceNo);
    setActions(null);
  }

  async function more() {
    add("human", script.choiceYes);
    await runSequence(script.afterYesMore);
    if (alive.current) setActions("end");
  }

  async function end() {
    add("human", script.choiceYes);
    await runSequence(script.afterYesEnd);
    if (alive.current) setActions("goodbye");
  }

  function goodbye() {
    add("human", script.goodbye);
    setActions(null);
  }

  return (
    <div
      className="central central-600 about-chat"
      style={{ backgroundImage: `url("${script.background}")` }}
    >
      <div className="about-chat-inner">
        {messages.map((message) => (
          <div
            className={`chat-line${message.role === "human" ? " human" : ""}`}
            key={message.id}
          >
            <div className="chat-bubble">{message.text}</div>
          </div>
        ))}

        {busy ? <div className="chat-typing">正在输入...</div> : null}

        {actions === "intro" ? (
          <div className="chat-actions">
            <button className="chat-btn" type="button" onClick={chooseYes}>
              {script.choiceYes}
            </button>
            <button className="chat-btn" type="button" onClick={chooseNo}>
              {script.choiceNo}
            </button>
          </div>
        ) : null}

        {actions === "more" || actions === "end" ? (
          <div className="chat-actions">
            <button
              className="chat-btn"
              type="button"
              onClick={actions === "more" ? more : end}
            >
              {script.choiceYes}
            </button>
          </div>
        ) : null}

        {actions === "goodbye" ? (
          <div className="chat-actions">
            <button className="chat-btn" type="button" onClick={goodbye}>
              {script.goodbye}
            </button>
          </div>
        ) : null}
      </div>
    </div>
  );
}
