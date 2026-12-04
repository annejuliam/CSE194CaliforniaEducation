import { useState } from 'react';
import schools from '../data/schools_sample.json';
import './page-styles/Comparison.css';

// Keep the original CDS identifier as a string: school names and coordinates
// are not unique identifiers (four Kearny schools share the same location).
const measures = [
    { label: 'Enrollment (K–12)', field: 'enrollment_k12', kind: 'count' },
    { label: 'Free / reduced-price meal eligibility', field: 'frpm_eligible_share', kind: 'percent' },
    { label: 'ELA Distance from Standard (2025 Dashboard)', field: 'ela_distance_from_standard', kind: 'distance', colorField: 'ela_dashboard_color' },
    { label: 'Math Distance from Standard (2025 Dashboard)', field: 'math_distance_from_standard', kind: 'distance', colorField: 'math_dashboard_color' },
    { label: 'Combined four-/five-year graduation rate', field: 'grad_combined_share', kind: 'percent' },
];

function formatValue(school, { field, kind, colorField }) {
    const value = school[field];
    // Do not coerce null or an empty string to zero. A real zero is valid data.
    if (typeof value !== 'number' || !Number.isFinite(value)) return 'Not available';

    if (kind === 'percent') {
        // Source shares are fractions (0–1); Intl performs the percentage conversion.
        return new Intl.NumberFormat('en-US', {
            style: 'percent',
            minimumFractionDigits: 1,
            maximumFractionDigits: 1,
        }).format(value);
    }

    if (kind === 'distance') {
        const points = new Intl.NumberFormat('en-US', {
            maximumFractionDigits: 1,
            signDisplay: 'exceptZero',
        }).format(value);
        const color = colorField ? school[colorField] : null;
        return color ? `${points} · ${color}` : points;
    }

    return new Intl.NumberFormat('en-US', { maximumFractionDigits: 0 }).format(value);
}

function SchoolSelector({ label, value, onChange }) {
    return (
        <label className="school-selector">
            {label}
            <select value={value} onChange={(event) => onChange(event.target.value)}>
                {schools.map((school) => (
                    <option key={school.cds_code} value={school.cds_code}>
                        {school.school_name}
                    </option>
                ))}
            </select>
        </label>
    );
}

function Comparison() {
    const [firstId, setFirstId] = useState(schools[0].cds_code);
    const [secondId, setSecondId] = useState(schools[1].cds_code);
    const firstSchool = schools.find((school) => school.cds_code === firstId);
    const secondSchool = schools.find((school) => school.cds_code === secondId);

    return (
        <section id="comparison" className="comparison-section">
            <div className="comparison-content">
                <h2>Side-by-Side Comparison</h2>
                <p>Explore a pilot of 19 traditional, non-charter public high schools in
                    San Diego Unified. This sample does not represent all California schools.</p>
                <div className="school-selectors">
                    <SchoolSelector label="School A" value={firstId} onChange={setFirstId} />
                    <SchoolSelector label="School B" value={secondId} onChange={setSecondId} />
                </div>
                {firstId === secondId && <p role="status">You are viewing the same school twice.</p>}
                <div className="comparison-scroll" tabIndex="0" role="region" aria-label="School comparison table">
                    <table className="comparison-table">
                        <caption>
                            Enrollment and meal eligibility: 2024–25 (pilot) / newer FRPM where joined.
                            ELA and Math: 2025 California School Dashboard Distance from Standard
                            (from spring 2025 Smarter Balanced state tests). Graduation: 2025 Dashboard.
                        </caption>
                        <thead>
                            <tr>
                                <th scope="col">Measure</th>
                                <th scope="col">{firstSchool.school_name}</th>
                                <th scope="col">{secondSchool.school_name}</th>
                            </tr>
                        </thead>
                        <tbody>
                            {measures.map((measure) => (
                                <tr key={measure.field}>
                                    <th scope="row">{measure.label}</th>
                                    <td>{formatValue(firstSchool, measure)}</td>
                                    <td>{formatValue(secondSchool, measure)}</td>
                                </tr>
                            ))}
                        </tbody>
                    </table>
                </div>
                <p>Meal eligibility is not household income. Distance from Standard is the
                    average points above (+) or below (−) the “Standard Met” score on the state
                    English or math test. Graduation combines four- and five-year outcomes; its
                    cohort is different from the enrollment population. These indicators are not
                    a school quality ranking.</p>
                <p>Household income, spending, staffing ratios, and AP/IB offerings are not
                    available in this pilot.</p>
                <p>Sources: <a href="https://www.cde.ca.gov/ds/ad/filessp.asp">CDE meal eligibility and enrollment</a>
                    {' · '}<a href="https://www.cde.ca.gov/ta/ac/cm/">California School Dashboard academic indicators</a>
                    {' · '}<a href="https://www.cde.ca.gov/ta/ac/cm/graddatafiles.asp">CDE graduation data</a>.
                    School selection uses the CDE directory snapshot from October 29, 2026.</p>
            </div>
        </section>
    );
}

export default Comparison;
