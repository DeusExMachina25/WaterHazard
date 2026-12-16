// Sends alert text to the crew lead's Telegram chat through a bot.
//
// Telegram's Bot API is free and needs no business verification, which is why it is
// the MVP channel. WhatsApp (through Meta's Cloud API) can be added later as another
// Notifier without touching the alert logic.

export interface Notifier {
  /** Returns true if the message was delivered. Never throws. */
  send(chatId: string, text: string): Promise<boolean>;
}

export class TelegramNotifier implements Notifier {
  constructor(
    private token: string,
    private fetchFn: typeof fetch = fetch,
    private timeoutMs = 5000,
  ) {}

  static fromEnv(): TelegramNotifier | null {
    const token = Deno.env.get("TELEGRAM_BOT_TOKEN");
    return token ? new TelegramNotifier(token) : null;
  }

  async send(chatId: string, text: string): Promise<boolean> {
    try {
      const res = await this.fetchFn(`https://api.telegram.org/bot${this.token}/sendMessage`, {
        method: "POST",
        headers: { "content-type": "application/json" },
        // Plain text (no parse_mode), so site names with * or _ can't break the message.
        body: JSON.stringify({ chat_id: chatId, text, disable_web_page_preview: true }),
        signal: AbortSignal.timeout(this.timeoutMs),
      });
      if (!res.ok) {
        // Log the status only: the URL holds the bot token.
        console.error(`telegram: HTTP ${res.status}`);
        await res.body?.cancel();
        return false;
      }
      await res.body?.cancel();
      return true;
    } catch (e) {
      console.error(`telegram: ${e instanceof Error ? e.name : "error"}`);
      return false;
    }
  }
}

/** Used when no bot token is set: logs instead of sending, and reports "not delivered". */
export class LogOnlyNotifier implements Notifier {
  send(chatId: string, text: string): Promise<boolean> {
    console.warn(`alert not sent (TELEGRAM_BOT_TOKEN unset) to ${chatId}:\n${text}`);
    return Promise.resolve(false);
  }
}
