-- All prices, rates, times and limits here are invented estimates, not Pike data.

CREATE TABLE materials (
    name TEXT PRIMARY KEY,
    cost_per_swatch NUMERIC NOT NULL  -- pounds
);

CREATE TABLE material_colours (
    material TEXT NOT NULL REFERENCES materials (name),
    colour TEXT NOT NULL,
    PRIMARY KEY (material, colour)
);

CREATE TABLE settings (
    name TEXT PRIMARY KEY,
    value NUMERIC NOT NULL
);

INSERT INTO materials (name, cost_per_swatch) VALUES
    ('Cotton velvet', 1.30),
    ('Wool weave', 1.00),
    ('Linen blend', 0.80),
    ('lambs wool', 1.50);

INSERT INTO material_colours (material, colour) VALUES
    ('Cotton velvet', 'Navy'),
    ('Cotton velvet', 'Sage'),
    ('Cotton velvet', 'Charcoal'),
    ('Cotton velvet', 'Burgundy'),
    ('Cotton velvet', 'Teal'),
    ('Cotton velvet', 'Mustard'),
    ('Cotton velvet', 'Blush'),
    ('Cotton velvet', 'Forest green'),
    ('Wool weave', 'Ochre'),
    ('Wool weave', 'Charcoal'),
    ('Wool weave', 'Cream'),
    ('Wool weave', 'Rust'),
    ('Wool weave', 'Heather'),
    ('Wool weave', 'Moss'),
    ('Wool weave', 'Slate'),
    ('Wool weave', 'Oatmeal'),
    ('Linen blend', 'Natural'),
    ('Linen blend', 'Sage'),
    ('Linen blend', 'Navy'),
    ('Linen blend', 'White'),
    ('Linen blend', 'Stone'),
    ('Linen blend', 'Duck egg'),
    ('Linen blend', 'Terracotta'),
    ('Linen blend', 'Dove grey'),
    ('lambs wool', 'black'),
    ('lambs wool', 'white');

INSERT INTO settings (name, value) VALUES
    -- Money
    ('worker_rate', 22),                      -- pounds per hour
    ('machine_rate', 35),                     -- pounds per hour
    ('margin', 0.30),                         -- 0.30 means 30% added to cost
    ('shipping_per_order', 25),               -- pounds
    ('shipping_per_book', 0.40),              -- pounds
    -- Time
    ('shipping_days', 3),
    ('worker_setup_minutes_per_swatch', 30),
    ('worker_minutes_per_swatch_made', 5),
    ('machine_setup_minutes_per_swatch', 60),
    ('machine_minutes_per_swatch_made', 2.4),
    ('worker_hours_per_day', 7.5),
    ('machine_hours_per_day', 8),
    -- Rule limits
    ('min_swatches_per_book', 1),
    ('max_swatches_per_book', 20),
    ('min_books', 10),
    ('max_books', 5000);
