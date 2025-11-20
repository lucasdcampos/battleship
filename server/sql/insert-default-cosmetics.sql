-- ---------------------------------
-- SHIP SKINS (4 Types: DESTROYER, BATTLESHIP, AIRCRAFT, SUBMARINE)
-- ---------------------------------

INSERT INTO "cosmetic" ("type", "price", "description", "link") VALUES
('DESTROYER', 50, 'Destroyer Pirata', 'skins/F00001.png'),
('BATTLESHIP', 50, 'Encouraçado Pirata', 'skins/G00001.png'),
('AIRCRAFT', 50, 'Porta-Aviões Pirata', 'skins/I00001.png'),
('SUBMARINE', 50, 'Submarino Pirata', 'skins/H00001.png'),

('DESTROYER', 50, 'Destroyer Espacial', 'skins/F00003.png'),
('BATTLESHIP', 50, 'Encouraçado Espacial', 'skins/G00003.png'),
('AIRCRAFT', 50, 'Porta-Aviões Espacial', 'skins/H00003.png'),
('SUBMARINE', 50, 'Submarino Espacial', 'skins/I00003.png'),

('DESTROYER', 50, 'Destoyer Submarino', 'skins/F00004.png'),
('BATTLESHIP', 50, 'Encouraçado Submarino', 'skins/G00004.png'),
('AIRCRAFT', 50, 'Porta-Aviões Submarino', 'skins/H00004.png'),
('SUBMARINE', 50, 'Submarino Submarino', 'skins/I00004.png');

-- DEFAULT SHIP SKINS (Price = 0)
INSERT INTO "cosmetic" ("type", "price", "description", "link") VALUES
('DESTROYER', 0, 'Destroyer Padrão', 'skins/F00002.png'),
('BATTLESHIP', 0, 'Encouraçado Padrão', 'skins/G00002.png'),
('AIRCRAFT', 0, 'Porta-Aviões Padrão', 'skins/H00002.png'),
('SUBMARINE', 0, 'Submarino Padrão', 'skins/I00002.png');

-- ---------------------------------
-- ICONS
-- ---------------------------------

INSERT INTO "cosmetic" ("type", "price", "description", "link") VALUES
('ICON', 0, 'Padrão', 'icons/E00001.png'), -- DEFAULT ICON
('ICON', 30, 'F#¢k', 'icons/E00002.png'),
('ICON', 30, 'Capitão', 'icons/E00003.png'),
('ICON', 30, 'Chapéu de Palha', 'icons/E00004.png'),
('ICON', 30, 'Tartaruga Pirata', 'icons/E00005.png'),
('ICON', 30, 'Pinguim Marinheiro', 'icons/E00006.png'),
('ICON', 30, 'Capitão Golfinho', 'icons/E00007.png'),
('ICON', 30, 'Polvo Pirata', 'icons/E00008.png'),
('ICON', 30, 'Capitão Gato', 'icons/E00009.png');

-- ---------------------------------
-- BACKGROUNDS
-- ---------------------------------

INSERT INTO "cosmetic" ("type", "price", "description", "link") VALUES
('BACKGROUND', 30, 'Brasil', 'backgrounds/A00001.png'), -- DEFAULT BACKGROUND
('BACKGROUND', 30, 'Navegador', 'backgrounds/A00002.png'),
('BACKGROUND', 30, 'Pirate Windows', 'backgrounds/A00003.png'),
('BACKGROUND', 30, 'Piratas do Caribe', 'backgrounds/A00004.png'),
('BACKGROUND', 0, 'Dev Pirata', 'backgrounds/A00005.png'),
('BACKGROUND', 30, 'Batalha Vulcânica', 'backgrounds/A00006.png'),
('BACKGROUND', 30, 'Batalha Glacial', 'backgrounds/A00007.png'),
('BACKGROUND', 30, 'Batalha Espacial', 'backgrounds/A00008.png'),
('BACKGROUND', 30, 'Batalha Naval', 'backgrounds/A00009.png');

-- ---------------------------------
-- EFFECTS
-- ---------------------------------

INSERT INTO "cosmetic" ("type", "price", "description", "link") VALUES
('EFFECT', 0, 'Vortex', 'effects/D00001.png'), -- DEFAULT EFFECT
('EFFECT', 30, 'Espacial', 'effects/D00002.png'),
('EFFECT', 30, 'Flame', 'effects/D00003.png'),
('EFFECT', 30, 'Water', 'effects/D00004.png');