-- 1. ENUMS (Types)
create type public.matchstate as enum ('LOBBY', 'SHIP_PLACEMENT', 'ACTIVE', 'FINISHED', 'CARD_PICKING');
create type public.shiporientation as enum ('HORIZONTAL', 'VERTICAL');

-- 2. TABLES (Without Foreign Keys)

-- Table: user
create table public.user (
  user_id character varying(36) not null,
  username character varying(32) not null,
  email character varying(62) not null,
  password character varying(255) not null,
  coins bigint not null,
  user_config_id bigint not null,
  constraint user_pkey primary key (user_id),
  constraint user_email_key unique (email),
  constraint user_username_key unique (username)
) TABLESPACE pg_default;

-- Table: ship
create table public.ship (
  ship_id character varying(36) not null default gen_random_uuid (),
  name character varying(255) not null,
  length bigint not null,
  constraint ship_pkey primary key (ship_id),
  constraint ship_name_key unique (name)
) TABLESPACE pg_default;

-- Table: card
create table public.card (
  card_name character varying(64) not null,
  description character varying(255) not null,
  card_id character varying not null default gen_random_uuid (),
  link character varying null,
  price bigint null,
  constraint card_pkey primary key (card_id),
  constraint card_card_id_2_key unique (card_id),
  constraint card_card_name_key unique (card_name)
) TABLESPACE pg_default;

-- Table: cosmetic
create table public.cosmetic (
  cosmetic_id serial not null,
  type character varying(10) not null,
  price bigint not null,
  description character varying(255) not null,
  link character varying(255) not null,
  constraint cosmetic_pkey primary key (cosmetic_id)
) TABLESPACE pg_default;

-- Table: match
create table public.match (
  match_id character varying(36) not null default gen_random_uuid (),
  winner_user_id character varying(36) null,
  max_players bigint not null default '2'::bigint,
  board_size bigint not null default '10'::bigint,
  state public.matchstate not null default 'LOBBY'::matchstate,
  current_user_id character varying(36) null,
  password character varying(50) null,
  room_name character varying not null,
  is_private boolean not null default false,
  creator_user_id character varying not null,
  created_at timestamp without time zone null default now(),
  constraint battleship_game_pkey primary key (match_id)
) TABLESPACE pg_default;

-- Table: deck
create table public.deck (
  match_id character varying(36) not null,
  user_id character varying(36) not null,
  card_id character varying not null,
  is_used boolean not null default false,
  constraint deck_pkey primary key (match_id, user_id, card_id)
) TABLESPACE pg_default;

-- Table: match_grid_cell
create table public.match_grid_cell (
  match_id character varying(36) not null,
  user_id character varying(36) not null,
  x bigint not null,
  y bigint not null,
  is_hit boolean not null default false,
  ship_id character varying(36) null,
  constraint game_grid_cell_pkey primary key (match_id, user_id, x, y)
) TABLESPACE pg_default;

-- Table: player
create table public.player (
  match_id character varying(36) not null,
  user_id character varying(36) not null,
  constraint player_pkey primary key (match_id, user_id)
) TABLESPACE pg_default;

-- Table: player_ship
create table public.player_ship (
  match_id character varying(36) not null,
  user_id character varying(36) not null,
  ship_id character varying(36) not null,
  head_coord_x bigint not null,
  head_coord_y bigint not null,
  orientation public.shiporientation not null,
  hits bigint not null default '0'::bigint,
  is_sunk boolean not null default false,
  constraint player_ship_pkey primary key (match_id, user_id, ship_id)
) TABLESPACE pg_default;

-- Table: user_card
create table public.user_card (
  user_id character varying(36) not null,
  card_id character varying not null,
  constraint user_card_pkey primary key (user_id, card_id)
) TABLESPACE pg_default;

-- Table: user_config
create table public.user_config (
  user_config_id serial not null,
  user_id character varying(36) null,
  enabled_background bigint null,
  enabled_effect bigint null,
  enabled_icon bigint null,
  primary_color character varying(7) not null default '''#423d3d''::character varying'::character varying,
  secondary_color character varying(7) not null default '''#4369db''::character varying'::character varying,
  tertiary_color character varying(7) not null default '''#c27d2e''::character varying'::character varying,
  font_color character varying(7) not null default '''#ffffff''::character varying'::character varying,
  enabled_destroyer_1 bigint null,
  enabled_destroyer_2 bigint null,
  enabled_battleship bigint null,
  enabled_aircraft bigint null,
  enabled_submarine bigint null,
  constraint user_config_pkey primary key (user_config_id)
) TABLESPACE pg_default;

-- Table: user_cosmetics
create table public.user_cosmetics (
  user_id character varying(36) not null,
  cosmetic_id bigint not null,
  constraint user_cosmetics_pkey primary key (user_id, cosmetic_id)
) TABLESPACE pg_default;


-- 3. INDEXES

create index IF not exists idx_match_creator on public.match using btree (creator_user_id) TABLESPACE pg_default;
create index IF not exists idx_match_grid_cell_match_user on public.match_grid_cell using btree (match_id, user_id) TABLESPACE pg_default;
create index IF not exists idx_match_grid_cell_ship_id on public.match_grid_cell using btree (ship_id) TABLESPACE pg_default;
create index IF not exists idx_player_match_user on public.player using btree (match_id, user_id) TABLESPACE pg_default;
create index IF not exists idx_player_match_id on public.player using btree (match_id) TABLESPACE pg_default;
create index IF not exists idx_player_ship_match_user on public.player_ship using btree (match_id, user_id) TABLESPACE pg_default;
create index IF not exists idx_player_ship_ship_id on public.player_ship using btree (ship_id) TABLESPACE pg_default;


-- 4. FOREIGN KEYS (ALTER TABLE)

-- Constraints for table: user
ALTER TABLE public.user ADD CONSTRAINT user_fk0 FOREIGN KEY (user_config_id) REFERENCES user_config (user_config_id) ON DELETE RESTRICT;

-- Constraints for table: match
ALTER TABLE public.match ADD CONSTRAINT match_creator_user_id_fkey FOREIGN KEY (creator_user_id) REFERENCES "user" (user_id) ON UPDATE CASCADE ON DELETE CASCADE;
ALTER TABLE public.match ADD CONSTRAINT match_current_user_id_fkey FOREIGN KEY (current_user_id) REFERENCES "user" (user_id) ON UPDATE CASCADE ON DELETE CASCADE;
ALTER TABLE public.match ADD CONSTRAINT match_winner_user_id_fkey FOREIGN KEY (winner_user_id) REFERENCES "user" (user_id) ON UPDATE CASCADE ON DELETE CASCADE;

-- Constraints for table: deck
ALTER TABLE public.deck ADD CONSTRAINT deck_card_id_fkey FOREIGN KEY (card_id) REFERENCES card (card_id);
ALTER TABLE public.deck ADD CONSTRAINT deck_match_id_user_id_fkey FOREIGN KEY (match_id, user_id) REFERENCES player (match_id, user_id) ON UPDATE CASCADE ON DELETE CASCADE;

-- Constraints for table: match_grid_cell
ALTER TABLE public.match_grid_cell ADD CONSTRAINT game_grid_cell_fk_player FOREIGN KEY (match_id, user_id) REFERENCES player (match_id, user_id) ON DELETE CASCADE;

-- Constraints for table: player
ALTER TABLE public.player ADD CONSTRAINT player_fk1 FOREIGN KEY (user_id) REFERENCES "user" (user_id) ON DELETE CASCADE;
ALTER TABLE public.player ADD CONSTRAINT player_match_id_fkey FOREIGN KEY (match_id) REFERENCES match (match_id) ON UPDATE CASCADE ON DELETE CASCADE;

-- Constraints for table: player_ship
ALTER TABLE public.player_ship ADD CONSTRAINT player_ship_fk_player FOREIGN KEY (match_id, user_id) REFERENCES player (match_id, user_id) ON DELETE CASCADE;
ALTER TABLE public.player_ship ADD CONSTRAINT player_ship_fk_ship FOREIGN KEY (ship_id) REFERENCES ship (ship_id) ON DELETE RESTRICT;

-- Constraints for table: user_card
ALTER TABLE public.user_card ADD CONSTRAINT user_card_card_id_fkey FOREIGN KEY (card_id) REFERENCES card (card_id);
ALTER TABLE public.user_card ADD CONSTRAINT user_card_fk0 FOREIGN KEY (user_id) REFERENCES "user" (user_id) ON DELETE CASCADE;

-- Constraints for table: user_config
ALTER TABLE public.user_config ADD CONSTRAINT fk_config_background FOREIGN KEY (enabled_background) REFERENCES cosmetic (cosmetic_id) ON DELETE RESTRICT;
ALTER TABLE public.user_config ADD CONSTRAINT fk_config_effect FOREIGN KEY (enabled_effect) REFERENCES cosmetic (cosmetic_id) ON DELETE RESTRICT;
ALTER TABLE public.user_config ADD CONSTRAINT fk_config_icon FOREIGN KEY (enabled_icon) REFERENCES cosmetic (cosmetic_id) ON DELETE RESTRICT;

-- Constraints for table: user_cosmetics
ALTER TABLE public.user_cosmetics ADD CONSTRAINT user_cosmetics_fk0 FOREIGN KEY (user_id) REFERENCES "user" (user_id) ON DELETE CASCADE;
ALTER TABLE public.user_cosmetics ADD CONSTRAINT user_cosmetics_fk1 FOREIGN KEY (cosmetic_id) REFERENCES cosmetic (cosmetic_id) ON DELETE CASCADE;


-- 5. DATA INSERTION

INSERT INTO "public"."card" ("card_name", "description", "link", "price") VALUES
('dano_horizontal1', 'Tiro que causa dano na horizontal de tamanho 3', 'cards/C00014.png', '0'),
('dano_vertical1', 'Tiro que causa dano na vertical de tamanho 3', 'cards/C00013.png', '0'),
('dano_horizontal2', 'Tiro que causa dano na horizontal de tamanho 5', 'cards/C00015.png', '200'),
('hit_kill', 'Se atingir um navio, o destrói por completo', 'cards/C00002.png', '500'),
('dano_quadrado', 'Tiro que causa dano em formato de quadrado 2x2', 'cards/C00016.png', '300'),
('dano_cruz1', 'Tiro que causa dano em cruz de tamanho 3x3', 'cards/C00010.png', '0'),
('dano_cruz2', 'Tiro que causa dano em cruz de tamanho 5x5', 'cards/C00011.png', '200'),
('dano_vertical2', 'Tiro que causa dano na vertical de tamanho 5', 'cards/C00013.png', '200'),
('dano_aleatorio', 'Tiro que causa dano aleatório em algum navio inimigo', 'cards/C00001.png', '500');

INSERT INTO "public"."cosmetic" ("type", "price", "description", "link") VALUES
('DESTROYER', '50', 'Destroyer Pirata', 'skins/F00001.png'),
('BATTLESHIP', '50', 'Encouraçado Pirata', 'skins/G00001.png'),
('AIRCRAFT', '50', 'Porta-Aviões Pirata', 'skins/I00001.png'),
('SUBMARINE', '50', 'Submarino Pirata', 'skins/H00001.png'),
('DESTROYER', '50', 'Destroyer Espacial', 'skins/F00003.png'),
('BATTLESHIP', '50', 'Encouraçado Espacial', 'skins/G00003.png'),
('AIRCRAFT', '50', 'Porta-Aviões Espacial', 'skins/H00003.png'),
('SUBMARINE', '50', 'Submarino Espacial', 'skins/I00003.png'),
('DESTROYER', '50', 'Destoyer Submarino', 'skins/F00004.png'),
('BATTLESHIP', '50', 'Encouraçado Submarino', 'skins/G00004.png'),
('AIRCRAFT', '50', 'Porta-Aviões Submarino', 'skins/H00004.png'),
('SUBMARINE', '50', 'Submarino Submarino', 'skins/I00004.png'),
('DESTROYER', '0', 'Destroyer Padrão', 'skins/F00002.png'),
('BATTLESHIP', '0', 'Encouraçado Padrão', 'skins/G00002.png'),
('AIRCRAFT', '0', 'Porta-Aviões Padrão', 'skins/H00002.png'),
('SUBMARINE', '0', 'Submarino Padrão', 'skins/I00002.png'),
('ICON', '0', 'Padrão', 'icons/E00001.png'),
('ICON', '30', 'F#¢k', 'icons/E00002.png'),
('ICON', '30', 'Capitão', 'icons/E00003.png'),
('ICON', '30', 'Chapéu de Palha', 'icons/E00004.png'),
('ICON', '30', 'Tartaruga Pirata', 'icons/E00005.png'),
('ICON', '30', 'Pinguim Marinheiro', 'icons/E00006.png'),
('ICON', '30', 'Capitão Golfinho', 'icons/E00007.png'),
('ICON', '30', 'Polvo Pirata', 'icons/E00008.png'),
('ICON', '30', 'Capitão Gato', 'icons/E00009.png'),
('BACKGROUND', '30', 'Brasil', 'backgrounds/A00001.png'),
('BACKGROUND', '30', 'Navegador', 'backgrounds/A00002.png'),
('BACKGROUND', '30', 'Pirate Windows', 'backgrounds/A00003.png'),
('BACKGROUND', '30', 'Piratas do Caribe', 'backgrounds/A00004.png'),
('BACKGROUND', '0', 'Dev Pirata', 'backgrounds/A00005.png'),
('BACKGROUND', '30', 'Batalha Vulcânica', 'backgrounds/A00006.png'),
('BACKGROUND', '30', 'Batalha Glacial', 'backgrounds/A00007.png'),
('BACKGROUND', '30', 'Batalha Espacial', 'backgrounds/A00008.png'),
('BACKGROUND', '30', 'Batalha Naval', 'backgrounds/A00009.png'),
('EFFECT', '0', 'Vortex', 'effects/D00001.gif'),
('EFFECT', '30', 'Espacial', 'effects/D00002.gif'),
('EFFECT', '30', 'Flame', 'effects/D00003.gif'),
('EFFECT', '30', 'Water', 'effects/D00004.gif');

INSERT INTO "public"."ship" ("name", "length") VALUES
('Destroyer 2', '2'),
('Encouraçado', '4'),
('Porta Aviões', '5'),
('Submarino', '3'),
('Destroyer 1', '2');