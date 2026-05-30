INSERT INTO inventory_item (name, category, spec, quantity, price, location, image, notes)
SELECT '丁腈橡胶 O 型圈', '密封件', '18 x 2.65mm', 120, 0.45, 'A区-1号架-第2层', '', '常用密封备件'
WHERE NOT EXISTS (SELECT 1 FROM inventory_item WHERE name = '丁腈橡胶 O 型圈');

INSERT INTO inventory_item (name, category, spec, quantity, price, location, image, notes)
SELECT '不锈钢内六角螺栓', '五金配件', 'M8 x 30', 8, 0.82, 'B区-3号架-第1层', '', '低于 20 颗建议补货'
WHERE NOT EXISTS (SELECT 1 FROM inventory_item WHERE name = '不锈钢内六角螺栓');
