-- 1. Full readable interaction matrix (Self-Join on nutrients)
SELECT
    ni.interaction_id,
    src.nutrient_name AS modifier_nutrient,
    src.category AS modifier_category,
    ni.interaction_type,
    ni.strength_tier,
    tgt.nutrient_name AS affected_nutrient,
    ni.mechanism_summary,
    ni.practical_guidance,
    ni.evidence_source
FROM nutrient_interactions ni
JOIN nutrients src ON ni.source_nutrient_id = src.nutrient_id
JOIN nutrients tgt ON ni.target_nutrient_id = tgt.nutrient_id
ORDER BY ni.interaction_type DESC, ni.strength_tier, tgt.nutrient_name;


-- 2. Summary count of enhancers vs. inhibitors by affected nutrient
SELECT
    tgt.nutrient_name AS affected_nutrient,
    SUM(CASE WHEN ni.interaction_type = 'Synergy / Enhancer' THEN 1 ELSE 0 END) AS enhancer_count,
    SUM(CASE WHEN ni.interaction_type = 'Antagonism / Inhibitor' THEN 1 ELSE 0 END) AS inhibitor_count,
    COUNT(*) AS total_documented_interactions
FROM nutrient_interactions ni
JOIN nutrients tgt ON ni.target_nutrient_id = tgt.nutrient_id
GROUP BY tgt.nutrient_name
ORDER BY total_documented_interactions DESC;


-- 3. Identify top enhancer foods for a target nutrient (e.g., Iron = 1089 via Vitamin C = 1162)
SELECT
    f.food_name,
    f.food_category,
    ROUND(fn.amount_per_100g, 2) AS vitamin_c_mg_per_100g,
    ni.practical_guidance
FROM food_nutrients fn
JOIN foods f ON fn.fdc_id = f.fdc_id
JOIN nutrient_interactions ni ON fn.nutrient_id = ni.source_nutrient_id
WHERE ni.target_nutrient_id = 1089
  AND ni.interaction_type = 'Synergy / Enhancer'
  AND fn.amount_per_100g > 0
ORDER BY fn.amount_per_100g DESC
LIMIT 15;

