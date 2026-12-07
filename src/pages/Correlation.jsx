export default function Correlation() {
    return (
        <section id="correlation" className="correlation-section">
            <h2>What the Data Shows</h2>

            <p>
                We conducted a Pearson correlation analysis on
                1,003 non-charter public high schools across California
                to explore the relationship between socioeconomic
                disadvantage and academic performance.
            </p>

            <img
                src={`${import.meta.env.BASE_URL}images/correlation_graphs.png`}
                alt="Scatter plots showing the relationship between
                meal eligibility and academic performance."
                className="correlation-image"
            />

            <p>
                English language arts had a correlation of -0.57,
                while mathematics had a correlation of -0.68.
                Schools with higher meal eligibility generally
                tended to perform below the state academic
                standard, with a stronger negative relationship
                in mathematics.
            </p>

            <p>
                While these findings suggest a relationship
                between socioeconomic disadvantage and academic
                performance, correlation doesn't imply causation.
            </p>
        </section>
    );
}