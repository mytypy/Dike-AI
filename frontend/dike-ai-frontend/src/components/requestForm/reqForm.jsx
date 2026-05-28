export default function TextForm({formText, onChange, sendForm}) {
    return (
          <section className="claim-box">
            <textarea
              onKeyDown={(e) => {
                if (e.key === "Enter" && !e.shiftKey) {
                e.preventDefault()
                sendForm()
              }
              }}
              onChange={onChange}
              value={formText.query}
              className="claim-textarea"
              placeholder="Введите новость/факт для проверки..."
              rows={3}
            />
            <div className="claim-footer">
              <span className="claim-hint">
                <kbd>Enter</kbd> — отправить · <kbd>Shift</kbd>+<kbd>Enter</kbd> — новая строка
              </span>
              <a className="claim-send" aria-label="Submit" onClick={sendForm}>
                <svg width="16" height="16" viewBox="0 0 18 18" fill="none">
                  <path d="M16 9L2 2l3 7-3 7 14-7z" fill="#fff" />
                </svg>
              </a>
            </div>
          </section>
    )
}