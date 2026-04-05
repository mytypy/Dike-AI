export default function CategoryList() {
    return (
        <div className="filter-tabs" role="tablist">
            <a className="filter-tab filter-tab--active" href="#">Все</a>
            <a className="filter-tab" href="#">Правда</a>
            <a className="filter-tab" href="#">Ложь</a>
            <a className="filter-tab" href="#">Заблуждение</a>
            <a className="filter-tab" href="#">Частичная правда</a>
            <a className="filter-tab" href="#">Нет данных</a>
            <a className="filter-tab" href="#">Ошибка</a>
        </div>
    )
}