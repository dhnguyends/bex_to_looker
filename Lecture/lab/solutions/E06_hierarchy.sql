-- E06 · Flatten an unbalanced parent-child hierarchy
-- Roadmap: Phase 3 · Looker: level columns + drill_fields (no native hierarchy object)
-- BW anchor: external hierarchy on the sales organisation. Unbalanced: UK, BR, JP, AU and IN are leaves
-- at level 3; DE, FR, ES, US and CA are leaves at level 4.

-- 6a. Recursive CTE: build each node's path from the root (WITH RECURSIVE is also BigQuery syntax)
CREATE OR REPLACE TABLE bw_lab.org_hier_flat AS
WITH RECURSIVE h(node_id, node_name, lvl, path) AS (
    SELECT node_id, node_name, 1, [node_name]
    FROM bw_lab.org_hier
    WHERE parent_id IS NULL
    UNION ALL
    SELECT c.node_id, c.node_name, h.lvl + 1, list_append(h.path, c.node_name)
    FROM bw_lab.org_hier c
    JOIN h ON c.parent_id = h.node_id
)
SELECT node_id AS leaf_id,
       lvl     AS leaf_level,
       path[1]                                      AS level_1,
       coalesce(path[2], path[1])                   AS level_2,
       coalesce(path[3], path[2], path[1])          AS level_3,
       coalesce(path[4], path[3], path[2], path[1]) AS level_4   -- fill-down for short branches
FROM h
WHERE node_id NOT IN (SELECT parent_id FROM bw_lab.org_hier WHERE parent_id IS NOT NULL);

SELECT * FROM bw_lab.org_hier_flat ORDER BY level_2, level_3, level_4;

-- 6b. Hierarchy report with node totals (BEx: hierarchy display with result rows) using ROLLUP
SELECT coalesce(h.level_2, '(Total)')               AS region_node,
       coalesce(h.level_3, '')                      AS subregion_node,
       coalesce(h.level_4, '')                      AS country_node,
       SUM(e.net_value)                             AS revenue_2025
FROM sem.order_items_explore e
JOIN bw_lab.org_hier_flat h ON h.leaf_id = e.country_code
WHERE e.is_booked AND e.created_year = 2025
GROUP BY ROLLUP (h.level_2, h.level_3, h.level_4)
ORDER BY h.level_2 NULLS FIRST, h.level_3 NULLS FIRST, h.level_4 NULLS FIRST;

-- 6c. A view for Superset (Sunburst / Treemap / drill-by on level_2 > level_3 > level_4)
CREATE OR REPLACE VIEW sem.order_items_hier AS
SELECT e.*, h.level_1, h.level_2, h.level_3, h.level_4
FROM sem.order_items_explore e
JOIN bw_lab.org_hier_flat h ON h.leaf_id = e.country_code;
