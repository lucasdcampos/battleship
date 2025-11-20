CREATE TABLE IF NOT EXISTS "user" (
	"user_id" varchar(36) NOT NULL UNIQUE,
	"username" varchar(32) NOT NULL UNIQUE,
	"email" varchar(62) NOT NULL UNIQUE,
	"password" varchar(255) NOT NULL,
	"coins" bigint NOT NULL,
	"user_config_id" bigint NOT NULL,
	PRIMARY KEY ("user_id")
);

CREATE TABLE IF NOT EXISTS "user_config" (
	"user_config_id" serial NOT NULL UNIQUE,
	"user_id" varchar(36),
	"enabled_background" bigint,
	"enabled_skin" bigint,
	"enabled_effect" bigint,
	"enabled_icon" bigint,
	"primary_color" varchar(7) NOT NULL DEFAULT '#423d3d',
	"secondary_color" varchar(7) NOT NULL DEFAULT '#4369db',
	"tertiary_color" varchar(7) NOT NULL DEFAULT '#c27d2e',
	"font_color" varchar(7) NOT NULL DEFAULT '#ffffff',
	PRIMARY KEY ("user_config_id")
);

CREATE TABLE IF NOT EXISTS "cosmetic" (
	"cosmetic_id" serial NOT NULL UNIQUE,
	"type" varchar(10) NOT NULL,
	"price" bigint NOT NULL,
	"description" varchar(255) NOT NULL,
	"link" varchar(255) NOT NULL,
	PRIMARY KEY ("cosmetic_id")
);

CREATE TABLE IF NOT EXISTS "user_cosmetics" (
	"user_id" varchar(36) NOT NULL,
	"cosmetic_id" bigint NOT NULL,
	PRIMARY KEY ("user_id", "cosmetic_id")
);

CREATE TABLE IF NOT EXISTS "battleship_game" (
	"match_id" varchar(36) NOT NULL UNIQUE,
	"winner_user_id" varchar(36),
	"max_players" bigint NOT NULL DEFAULT '2',
	"board_size" bigint NOT NULL DEFAULT '10',
	"state" varchar(20) NOT NULL DEFAULT 'LOBBY',
	"current_player_id" varchar(36),
	"current_players" bigint NOT NULL,
	"password" varchar(50) NOT NULL,
	PRIMARY KEY ("match_id")
);

CREATE TABLE IF NOT EXISTS "player" (
	"match_id" varchar(36) NOT NULL,
	"user_id" varchar(36) NOT NULL,
	PRIMARY KEY ("match_id", "user_id")
);

CREATE TABLE IF NOT EXISTS "card" (
	"card_id" serial NOT NULL UNIQUE,
	"card_name" varchar(64) NOT NULL UNIQUE,
	"description" varchar(255) NOT NULL,
	"cooldown" bigint NOT NULL,
	PRIMARY KEY ("card_id")
);

CREATE TABLE IF NOT EXISTS "ship" (
	"ship_id" varchar(36) NOT NULL UNIQUE,
	"name" varchar(255) NOT NULL UNIQUE,
	"length" bigint NOT NULL,
	PRIMARY KEY ("ship_id")
);

CREATE TABLE IF NOT EXISTS "user_card" (
	"user_card_id" serial NOT NULL,
	"user_id" varchar(36) NOT NULL,
	"card_id" bigint NOT NULL,
	PRIMARY KEY ("user_card_id")
);

CREATE TABLE IF NOT EXISTS "deck" (
	"deck_id" serial NOT NULL UNIQUE,
	"match_id" varchar(36) NOT NULL,
	"user_id" varchar(36) NOT NULL,
	"card_id" bigint NOT NULL,
	PRIMARY KEY ("deck_id")
);

CREATE TABLE IF NOT EXISTS "player_ship" (
	"match_id" varchar(36) NOT NULL,
	"user_id" varchar(36) NOT NULL,
	"ship_id" varchar(36) NOT NULL,
	"head_coord_x" bigint NOT NULL,
	"head_coord_y" bigint NOT NULL,
	"orientation" varchar(20) NOT NULL,
	"hits" bigint NOT NULL DEFAULT '0',
	"is_sunk" boolean NOT NULL DEFAULT false,
	PRIMARY KEY ("match_id", "user_id", "ship_id")
);

CREATE TABLE IF NOT EXISTS "game_grid_cell" (
	"match_id" varchar(36) NOT NULL,
	"user_id" varchar(36) NOT NULL,
	"x" bigint NOT NULL,
	"y" bigint NOT NULL,
	"is_hit" boolean NOT NULL DEFAULT false,
	"ship_id" varchar(36),
	PRIMARY KEY ("match_id", "user_id", "x", "y")
);

-- --- 2. FOREIGN KEY DEFINITIONS (CONSTRAINTS) ---

-- 1. Circular FKs between user and user_config
ALTER TABLE "user" ADD CONSTRAINT "user_fk0" FOREIGN KEY ("user_config_id") REFERENCES "user_config"("user_config_id") ON DELETE RESTRICT;

-- 2. FKs for user_cosmetics
ALTER TABLE "user_cosmetics" ADD CONSTRAINT "user_cosmetics_fk0" FOREIGN KEY ("user_id") REFERENCES "user"("user_id") ON DELETE CASCADE;
ALTER TABLE "user_cosmetics" ADD CONSTRAINT "user_cosmetics_fk1" FOREIGN KEY ("cosmetic_id") REFERENCES "cosmetic"("cosmetic_id") ON DELETE CASCADE;

-- 3. The CORRECTED FKs for UserConfig -> Cosmetic
ALTER TABLE user_config
    ADD CONSTRAINT fk_config_background FOREIGN KEY (enabled_background)
    REFERENCES cosmetic(cosmetic_id) ON DELETE RESTRICT;

ALTER TABLE user_config
    ADD CONSTRAINT fk_config_skin FOREIGN KEY (enabled_skin)
    REFERENCES cosmetic(cosmetic_id) ON DELETE RESTRICT;

ALTER TABLE user_config
    ADD CONSTRAINT fk_config_effect FOREIGN KEY (enabled_effect)
    REFERENCES cosmetic(cosmetic_id) ON DELETE RESTRICT;

ALTER TABLE user_config
    ADD CONSTRAINT fk_config_icon FOREIGN KEY (enabled_icon)
    REFERENCES cosmetic(cosmetic_id) ON DELETE RESTRICT;

-- 4. FKs for the "player" table
ALTER TABLE "player" ADD CONSTRAINT "player_fk0" FOREIGN KEY ("match_id") REFERENCES "battleship_game"("match_id") ON DELETE CASCADE;
ALTER TABLE "player" ADD CONSTRAINT "player_fk1" FOREIGN KEY ("user_id") REFERENCES "user"("user_id") ON DELETE CASCADE;

-- 5. FKs for "deck" referencing the COMPOSITE KEY in "player"
ALTER TABLE "deck" ADD CONSTRAINT "deck_fk1" FOREIGN KEY ("match_id", "user_id")
    REFERENCES "player"("match_id", "user_id") ON DELETE CASCADE;

-- 6. FKs for the Card tables
ALTER TABLE "user_card" ADD CONSTRAINT "user_card_fk0" FOREIGN KEY ("user_id") REFERENCES "user"("user_id") ON DELETE CASCADE;
ALTER TABLE "user_card" ADD CONSTRAINT "user_card_fk1" FOREIGN KEY ("card_id") REFERENCES "card"("card_id") ON DELETE CASCADE;

-- 7. FK for deck referencing the generic 'card' table.
ALTER TABLE "deck" ADD CONSTRAINT "deck_fk3" FOREIGN KEY ("card_id")
    REFERENCES "card"("card_id") ON DELETE RESTRICT;

-- --- NEW CORRECTED CONSTRAINTS ---

-- 8. FKs for "player_ship" referencing the COMPOSITE KEY in "player"
-- This replaces player_ship_fk0 and player_ship_fk1 from your original schema.
ALTER TABLE "player_ship" ADD CONSTRAINT "player_ship_fk_player" FOREIGN KEY ("match_id", "user_id")
    REFERENCES "player"("match_id", "user_id") ON DELETE CASCADE;

-- 9. FKs for "player_ship" referencing "ship"
ALTER TABLE "player_ship" ADD CONSTRAINT "player_ship_fk_ship" FOREIGN KEY ("ship_id")
    REFERENCES "ship"("ship_id") ON DELETE RESTRICT;


-- 10. FKs for "game_grid_cell" referencing the COMPOSITE KEY in "player"
-- This replaces game_grid_cell_fk0 and game_grid_cell_fk1 from your original schema.
ALTER TABLE "game_grid_cell" ADD CONSTRAINT "game_grid_cell_fk_player" FOREIGN KEY ("match_id", "user_id")
    REFERENCES "player"("match_id", "user_id") ON DELETE CASCADE;

-- --- (Other DDL and FKs from your full schema would follow here) ---
