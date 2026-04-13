export default function CategoryList({categories, active, onClick}) {
    return (
        <div className="filter-tabs" role="tablist">
            <a onClick={() => onClick('Все')} className={`filter-tab ${active === 'Все' ? "filter-tab--active": ''}`} href="#">Все</a>
            {categories.map((data, index) => {
                return <a onClick={() => onClick(data)} className={`filter-tab ${active === data ? "filter-tab--active": ''}`} key={index}>{data}</a>
            })}
        </div>
    )
}