-- 1. Pathway coverage & evidence-tier breakdown
SELECT
    pathway_name,
    COUNT(*) AS total_links,
    SUM(CASE WHEN evidence_tier = 'Established' THEN 1 ELSE 0 END) AS established_count,
    SUM(CASE WHEN evidence_tier = 'Moderate' THEN 1 ELSE 0 END) AS moderate_count,
    SUM(CASE WHEN evidence_tier = 'Exploratory' THEN 1 ELSE 0 END) AS exploratory_count
FROM pathway_links
GROUP BY pathway_name
ORDER BY total_links DESC, pathway_name;

-- 2. Full nutrient-to-pathway audit view
SELECT
    pl.pathway_name,
    n.nutrient_id,
    n.category,
    pl.support_role,
    pl.evidence_tier,
    pl.evidence_source
FROM pathway_links pl
JOIN nutrients n ON n.nutrient_id = pl.nutrient_id
ORDER BY pl.pathway_name, pl.evidence_tier, n.nutrient_id;

-- 3. Meal profiles with caffeine cutoff / dip-risk flags
SELECT
    meal_id,
    meal_name,
    timing_window,
    glycemic_profile,
    caffeine_proximity_hrs,
    CASE
        WHEN caffeine_proximity_hrs < 4.0 THEN 'Late-day caffeine risk'
        WHEN glycemic_profile LIKE 'High-Glycemic%' OR glycemic_profile LIKE 'High-Load%' THEN 'Glycemic dip watch'
        ELSE 'Balanced window'
    END AS risk_flag
FROM meal_profiles
ORDER BY caffeine_proximity_hrs ASC, meal_name;