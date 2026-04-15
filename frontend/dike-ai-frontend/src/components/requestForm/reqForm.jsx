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
              <span className="claim-hint">Нажмите Enter для отправки или Shift+Enter для перехода на новую строку</span>
              <a className="claim-send" aria-label="Submit" onClick={sendForm}>
                <svg width="18" height="18" viewBox="0 0 18 18" fill="none">
                  <path d="M16 9L2 2l3 7-3 7 14-7z" fill="#8b9bc8" />
                </svg>
              </a>
            </div>
          </section>
    )
}