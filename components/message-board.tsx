"use client";

import { useMemo, useState, type FormEvent } from "react";

type Message = {
  id: number;
  name: string;
  qq: string;
  city: string;
  time: string;
  text: string;
  avatar?: string;
};

function relativeTime(value: string) {
  const time = new Date(value).getTime();
  if (Number.isNaN(time)) return value;
  const diff = Date.now() - time;
  const minutes = Math.floor(diff / 60_000);
  if (minutes < 1) return "刚刚";
  if (minutes < 60) return `${minutes}分钟前`;
  const hours = Math.floor(minutes / 60);
  if (hours < 24) return `${hours}小时前`;
  const days = Math.floor(hours / 24);
  if (days < 30) return `${days}天前`;
  const months = Math.floor(days / 30);
  if (months < 12) return `${months}个月前`;
  return `${Math.floor(months / 12)}年前`;
}

function formatNow() {
  const date = new Date();
  const pad = (value: number) => String(value).padStart(2, "0");
  return `${date.getFullYear()}-${pad(date.getMonth() + 1)}-${pad(
    date.getDate(),
  )} ${pad(date.getHours())}:${pad(date.getMinutes())}:${pad(
    date.getSeconds(),
  )}`;
}

export default function MessageBoard({ initial }: { initial: Message[] }) {
  const [messages, setMessages] = useState(initial);
  const [qq, setQq] = useState("");
  const [name, setName] = useState("");
  const [text, setText] = useState("");
  const [toast, setToast] = useState<{ text: string; error?: boolean } | null>(
    null,
  );

  const limit = useMemo(() => Math.max(messages.length, initial.length), [
    messages.length,
    initial.length,
  ]);

  function showToast(text: string, error = false) {
    setToast({ text, error });
    window.setTimeout(() => setToast(null), 2600);
  }

  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!/^\d{6,10}$/.test(qq.trim())) {
      showToast("请输入由 6-10 位数字组成的 QQ 号码。", true);
      return;
    }
    if (!name.trim()) {
      showToast("请填写你的昵称。", true);
      return;
    }
    if (text.trim().length <= 2) {
      showToast("留言内容至少要有两个字符。", true);
      return;
    }

    const next: Message = {
      id: Math.max(0, ...messages.map((item) => item.id)) + 1,
      name: name.trim(),
      qq: qq.trim(),
      city: "本地",
      time: formatNow(),
      text: text.trim(),
    };
    setMessages([next, ...messages]);
    setQq("");
    setName("");
    setText("");
    showToast("留言已收到（当前是本地演示，没有写入后台）。");
  }

  return (
    <div className="central central-800 bg">
      <a
        className="MessageButtonCard"
        href="#MessageArea"
        title="写留言"
        aria-label="写留言"
      >
        <svg className="Message-Icon" viewBox="0 0 24 24" aria-hidden="true">
          <path
            d="M12 3C6.5 3 2 6.6 2 11c0 2.2 1.1 4.2 2.9 5.6-.2 1.1-.7 2.1-1.4 3 1.7-.1 3.2-.6 4.4-1.5 1.3.5 2.7.8 4.1.8 5.5 0 10-3.6 10-8S17.5 3 12 3Zm-4.8 9.2a1.4 1.4 0 1 1 0-2.8 1.4 1.4 0 0 1 0 2.8Zm4.8 0a1.4 1.4 0 1 1 0-2.8 1.4 1.4 0 0 1 0 2.8Zm4.8 0a1.4 1.4 0 1 1 0-2.8 1.4 1.4 0 0 1 0 2.8Z"
            fill="currentColor"
          />
        </svg>
      </a>
      <div className="title mt-2rem">
        <h1>在这里写下我们的留言祝福</h1>
      </div>
      <h3>
        已收到 <b>{messages.length}</b> 条祝福留言
        <i className="jiequ">（显示最新 {limit} 条）</i>
      </h3>

      <div className="row">
        <div className="card col-lg-12">
          {messages.map((message) => (
            <div className="leavform" key={message.id}>
              <div className="textinfo">
                <div className="MsgTopInfo">
                  <i className="time">
                    {relativeTime(message.time)} <b className="yuan" />
                    {message.city || "未知"}
                  </i>
                </div>
                <div className="user_info">
                  {message.avatar ? (
                    <img src={message.avatar} alt={message.name} />
                  ) : (
                    <span className="msg-avatar">
                      {message.name.slice(0, 1)}
                    </span>
                  )}
                  <div className="head_content">
                    <div className="level">
                      访客 <b>#{message.id}</b>
                    </div>
                    <span className="name">{message.name}</span>
                  </div>
                </div>
                <div className="text">{message.text}</div>
              </div>
            </div>
          ))}

          <form className="leaving-form" onSubmit={submit}>
            <div className="inputbox" id="MessageArea">
              <img src="/lg/avatar-boy.png" alt="" className="avatar" />
              <input
                value={qq}
                onChange={(event) => setQq(event.target.value)}
                placeholder="请输入QQ号码"
                inputMode="numeric"
                aria-label="QQ号码"
              />
              <input
                className="nickname"
                value={name}
                onChange={(event) => setName(event.target.value)}
                placeholder="输入你的昵称"
                aria-label="昵称"
              />
            </div>
            <textarea
              value={text}
              onChange={(event) => setText(event.target.value)}
              rows={8}
              placeholder="请输入您的留言内容..."
              aria-label="留言内容"
            />
            <div className="input-sub">
              <button type="submit" className="tijiao">
                提交留言
              </button>
            </div>
          </form>
        </div>
      </div>

      {toast ? (
        <div className={`lg-toast${toast.error ? " error" : ""}`}>
          {toast.text}
        </div>
      ) : null}
    </div>
  );
}
