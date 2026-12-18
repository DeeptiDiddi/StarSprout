"""Procedural RPG quest generation engine for StarSprout."""

from dataclasses import dataclass
from datetime import datetime, timezone
import random
from typing import Final
from uuid import uuid4

from app.schemas import Quest, QuestTheme, THEME_LOOKUP


@dataclass(frozen=True)
class DifficultyProfile:
    """Defines complexity scaling rules for a given difficulty level."""

    label: str
    challenge_count: int
    gold_min: int
    gold_max: int
    include_twist: bool
    objective_modifier: str
    twist_prefix: str


DIFFICULTY_PROFILES: Final[dict[int, DifficultyProfile]] = {
    1: DifficultyProfile(
        label="Novice",
        challenge_count=1,
        gold_min=40,
        gold_max=90,
        include_twist=False,
        objective_modifier="",
        twist_prefix="",
    ),
    2: DifficultyProfile(
        label="Apprentice",
        challenge_count=2,
        gold_min=110,
        gold_max=200,
        include_twist=False,
        objective_modifier=" before nightfall",
        twist_prefix="",
    ),
    3: DifficultyProfile(
        label="Veteran",
        challenge_count=2,
        gold_min=240,
        gold_max=400,
        include_twist=True,
        objective_modifier=" while keeping casualties to a minimum",
        twist_prefix="Complication: ",
    ),
    4: DifficultyProfile(
        label="Heroic",
        challenge_count=3,
        gold_min=480,
        gold_max=750,
        include_twist=True,
        objective_modifier=" and seal the threat at its source",
        twist_prefix="Escalation: ",
    ),
    5: DifficultyProfile(
        label="Mythic",
        challenge_count=3,
        gold_min=900,
        gold_max=1500,
        include_twist=True,
        objective_modifier=" before a realm-wide catastrophe unfolds",
        twist_prefix="Cataclysmic Twist: ",
    ),
}


@dataclass(frozen=True)
class ThemeContent:
    """Structured narrative building blocks for a specific RPG theme."""

    title_adjectives: tuple[str, ...]
    title_nouns: tuple[str, ...]
    title_epithets: tuple[str, ...]
    locations: tuple[str, ...]
    quest_givers: tuple[str, ...]
    threats: tuple[str, ...]
    objectives: tuple[str, ...]
    challenges: tuple[str, ...]
    twists: tuple[str, ...]
    bonus_rewards: tuple[str, ...]


THEME_CONTENT: Final[dict[QuestTheme, ThemeContent]] = {
    "Forest": ThemeContent(
        title_adjectives=("Whispering", "Emerald", "Mossbound", "Thornwoven", "Moonlit", "Verdant"),
        title_nouns=("Canopy", "Sanctum", "Bramble", "Grove", "Rootgate", "Glade"),
        title_epithets=(
            "the Elder Bough",
            "Lost Spores",
            "the Hollow Stag",
            "Silver Bark",
            "Dusk",
            "the Wild",
        ),
        locations=(
            "the Whispering Canopy",
            "Elderbark Hollow",
            "the Bioluminescent Fen",
            "the Moss-Draped Monoliths",
            "the Thornwatch Ravine",
        ),
        quest_givers=(
            "an anxious grove-keeper",
            "a wounded ranger captain",
            "the village herbalist",
            "an ancient speaking stag",
            "a displaced woodcraft scout",
        ),
        threats=(
            "creeping spore-blight corrupting the stream",
            "a pack of shadow-pelted prowlers stalking travelers",
            "restless briar-sprites rerouting the forest trails",
            "an awakened heartwood colossus guarding the shrine",
            "poachers using forbidden alchemical snares",
        ),
        objectives=(
            "recover the three Moon-Petal Blooms",
            "purify the corrupted shrine spring",
            "escort the lost timber caravan safely to the border",
            "retrieve the stolen Sylvan Seed-Core",
            "relight the four ancient waystones along the path",
        ),
        challenges=(
            "Navigate shifting mist paths that erase footprints behind the party.",
            "Outmaneuver camouflaged canopy ambushers without triggering their alarm.",
            "Disarm toxic spore-pods blocking the narrow root bridge.",
            "Solve the seasonal rune-dial carved into the sacred oak.",
            "Endure a sudden twilight storm while defending the caravan.",
            "Calm a frenzied guardian beast without dealing a lethal blow.",
        ),
        twists=(
            "the blight is spreading faster than expected, turning friendly flora hostile.",
            "a rival band of treasure hunters is already racing toward the shrine.",
            "the guardian spirit will only yield if shown an heirloom of genuine mercy.",
        ),
        bonus_rewards=(
            "Sylvan Feather Cloak",
            "Elixir of Living Sap",
            "Barkskin Charm",
            "Starlight Longbow Blueprint",
            "Ranger Guild Favor",
        ),
    ),
    "Heist": ThemeContent(
        title_adjectives=("Gilded", "Velvet", "Clockwork", "Phantom", "Silent", "Crimson"),
        title_nouns=("Vault", "Ledger", "Masquerade", "Skybridge", "Coffer", "Gambit"),
        title_epithets=("Highglass", "the Iron Duke", "Midnight", "Zero-Bell", "Goldleaf", "the Syndicate"),
        locations=(
            "Highglass Manor during the solstice gala",
            "the Clockwork Treasury Spire",
            "the Velvet Lantern Auction House",
            "the Grand Canal Bond-Vault",
            "the Obsidian Opera Backstage",
        ),
        quest_givers=(
            "a disgraced noblewoman",
            "an anonymous broker known only as Rook",
            "a double-crossed master locksmith",
            "an undercover city auditor",
            "a retired phantom thief",
        ),
        threats=(
            "layered arcane tripwires synced to the chandelier chimes",
            "patrolling automaton sentries with heat-seeking lenses",
            "corrupt guild mercenaries guarding the lower lift",
            "a paranoid arch-magistrate inspecting every guest",
            "time-locked mercury seals inside the inner strongroom",
        ),
        objectives=(
            "swap the forged royal deed with the original parchment",
            "extract the ciphered blackmail ledger from the study safe",
            "liberate the confiscated Starlight Sapphire",
            "plant a tracking sigil inside the syndicate's vault",
            "extract an imprisoned informant before the midnight toast",
        ),
        challenges=(
            "Forge convincing gala invitations and pass the gatekeeper's scrutiny.",
            "Bypass pressure-sensitive marble tiles across the gallery hall.",
            "Pick a rotating three-ring dwarven tumbler within sixty seconds.",
            "Create a convincing distraction to draw guards away from the lift.",
            "Escape across slick slate rooftops while searchlights sweep below.",
            "Decode the vault warden's shifting passphrase mid-infiltration.",
        ),
        twists=(
            "a rival crew strikes the same vault ten minutes before your window opens.",
            "the target item has been moved to a decoy carriage awaiting departure.",
            "one of the hired lookouts is secretly on the magistrate's payroll.",
        ),
        bonus_rewards=(
            "Shadowstep Boots",
            "Masterwork Skeleton Key",
            "Syndicate Safe-House Pass",
            "Whisper-Silk Mask",
            "Unmarked Signet Ring",
        ),
    ),
    "Dungeon": ThemeContent(
        title_adjectives=("Sunken", "Obsidian", "Cursed", "Ironbound", "Forgotten", "Ashen"),
        title_nouns=("Catacombs", "Labyrinth", "Citadel", "Reliquary", "Ossuary", "Depths"),
        title_epithets=("King Malakor", "the Rusted Bell", "Echoes", "Silent Stone", "Dread", "the Deep"),
        locations=(
            "the Sunken Catacombs beneath Old Barrow",
            "the Obsidian Reliquary of King Malakor",
            "the Shifting Labyrinth of Brass Gears",
            "the Flooded Prison of Iron Chains",
            "the Ash-Sealed Crypt of First Wardens",
        ),
        quest_givers=(
            "a trembling relic scholar",
            "the last survivor of an expedition",
            "an abbey archivist",
            "a bounty magistrate",
            "a dwarven delve-master",
        ),
        threats=(
            "risen bone-forged sentinels patrolling the vaulted halls",
            "acidic seepage slowly flooding the lower chambers",
            "ancient pendulum blades hidden in darkened alcoves",
            "a bound wraith draining torchlight from intruders",
            "collapsing masonry triggered by heavy footsteps",
        ),
        objectives=(
            "recover the Crown Shard from the inner sanctum",
            "seal the cracked soul-brazier fueling the undead",
            "rescue the trapped cartographer and recover her maps",
            "defeat the crypt warden and claim the Vault Key",
            "extinguish the three cursed lanterns in the ossuary",
        ),
        challenges=(
            "Cross a crumbling chasm spanned only by slick stone chains.",
            "Align four mural statues to unlock the sealed sarcophagus door.",
            "Fight through an ambush of shield-bearing skeletons in tight corridors.",
            "Neutralize poison-dart vents guarding the central reliquary.",
            "Preserve dwindling light sources through a magic-dampening fog.",
            "Hold the narrow archway against waves of waking tomb guardians.",
        ),
        twists=(
            "taking the relic triggers a slow lockdown sealing every exit behind you.",
            "the dungeon's walls physically rotate whenever a bell tolls below.",
            "the missing scholar willingly woke the crypt to claim its forbidden lore.",
        ),
        bonus_rewards=(
            "Runed Iron Greaves",
            "Ever-Burning Lantern",
            "Warden's Bastion Shield",
            "Ancient Delver's Compass",
            "Sun-Blessed Amulet",
        ),
    ),
    "Mystery": ThemeContent(
        title_adjectives=("Crimson", "Silent", "Veiled", "Shattered", "Midnight", "Hollow"),
        title_nouns=("Alibi", "Bell-Tower", "Cipher", "Portrait", "Testament", "Confession"),
        title_epithets=("Fogharbor", "the Missing Heir", "Glass", "Ash", "Nine Chimes", "Ravenmoor"),
        locations=(
            "the fog-bound docks of Fogharbor",
            "Ravenmoor Manor during a sealed thunderstorm",
            "the Candlelit Archive of Clockwork Records",
            "the Old Observatory above Greycliff",
            "the Velvet Quill Tavern and its cellar tunnels",
        ),
        quest_givers=(
            "a troubled town constable",
            "a grieving younger sibling",
            "an eccentric clockmaker",
            "a nervous courthouse clerk",
            "an anonymous letter signed with wax",
        ),
        threats=(
            "a cunning culprit erasing witnesses one by one",
            "tampered evidence planted to frame an innocent apprentice",
            "bribed watchmen quietly sealing off the harbor",
            "a secret society intimidating anyone who asks questions",
            "a ticking midnight deadline before the accused is exiled",
        ),
        objectives=(
            "uncover the true identity of the Midnight Forger",
            "reconstruct the torn ledger pages to expose the embezzler",
            "find the missing magistrate before the bell strikes twelve",
            "prove the condemned alchemist's innocence with hard evidence",
            "decode the cipher hidden inside the manor's family portraits",
        ),
        challenges=(
            "Interrogate three suspects whose timelines contradict each other.",
            "Inspect the locked study without alerting the butler's hounds.",
            "Track muddy bootprints through crowded rain-slick alleyways.",
            "Break a dual-layer substitution cipher using library birth records.",
            "Survive a staged warehouse 'accident' meant to silence your investigation.",
            "Confront the culprit publicly using undeniable physical proof.",
        ),
        twists=(
            "the person who hired you actually forged the first clue to misdirect you.",
            "two seemingly unrelated disappearances share the exact same key.",
            "the key witness refuses to speak unless protected from an inside traitor.",
        ),
        bonus_rewards=(
            "Inspector's Truesight Monocle",
            "Magistrate's Letter of Commendation",
            "Encrypted Signet Locket",
            "Key to the Private Archives",
            "Silver Truth-Seeker Brooch",
        ),
    ),
    "Dragon": ThemeContent(
        title_adjectives=("Ashen", "Molten", "Cinder", "Stormscale", "Sovereign", "Scorched"),
        title_nouns=("Caldera", "Roost", "Fang", "Pyre", "Aerie", "Oath"),
        title_epithets=("Ignis-Vael", "Skyfire", "the Red Maw", "Obsidian Wing", "Emberfall", "the Wyrm"),
        locations=(
            "the Molten Caldera of Mount Cinder",
            "the Shattered Watchtower of Wyrmreach",
            "the Ash-Buried Hoard Cavern",
            "the Obsidian Spine Ridge",
            "the Scorched Valley of Glass Spires",
        ),
        quest_givers=(
            "a scarred dragon-hunter veteran",
            "the frantic high marshal of the border keep",
            "a pact-bound wyrm-scholar",
            "a highland smith whose forge was raided",
            "a frightened valley elder",
        ),
        threats=(
            "blistering thermal updrafts and falling volcanic boulders",
            "broods of aggressive cinder-drakes defending the outer cliffs",
            "an ancient wyrm awakening from a century-long slumber",
            "fanatical scale-cultists attempting to feed the dragon's fury",
            "rivers of cooling magma cutting off safe retreat routes",
        ),
        objectives=(
            "recover the stolen Dragonfire Core before the ritual completes",
            "drive the elder wyrm back from the border settlements",
            "rescue the trapped smiths from the caldera ledges",
            "shatter the three obsidian tether-stones empowering the drake",
            "negotiate or duel for an intact ember-scale from the nest",
        ),
        challenges=(
            "Scale jagged basalt cliffs battered by gale-force wingbeats.",
            "Hold cover behind obsidian pillars during sweeping flame breaths.",
            "Break through cultist vanguard guarding the caldera bridge.",
            "Cool a superheated vault gate using glacial runestones.",
            "Track the wounded wyrm across smoke-choked lava tubes.",
            "Coordinate ballista fire to ground the beast mid-flight.",
        ),
        twists=(
            "the dragon is guarding a clutch of unhatched eggs, making it relentless.",
            "a second younger drake swoops in from the clouds mid-battle.",
            "slaying the wyrm outright will destabilize the volcano's sleeping heart.",
        ),
        bonus_rewards=(
            "Wyrmscale Mantle",
            "Ember-Forged Greatsword",
            "Heatproof Obsidian Flask",
            "Dragonheart Gem",
            "Banner of the Ash-Slayer",
        ),
    ),
    "Space": ThemeContent(
        title_adjectives=("Orbital", "Quantum", "Derelict", "Nebula", "Solar", "Voidbound"),
        title_nouns=("Relay", "Freighter", "Horizon", "Beacon", "Cryo-Vault", "Sector"),
        title_epithets=("Kepler-9", "the Red Drift", "Zero-G", "Starfall", "Eclipse", "Aegis"),
        locations=(
            "the derelict ore-freighter USV Tartarus",
            "Outpost Kepler-9 on the edge of the Crimson Nebula",
            "the shattered Orbital Relay Ring above Titan",
            "a drifting cryo-ark caught in a magnetar's pull",
            "the subterranean listening dome on Ice-Moon Vesper",
        ),
        quest_givers=(
            "a frantic station communications officer",
            "a stranded salvage pilot",
            "an eccentric xenobiology researcher",
            "the ship's fragmented emergency AI",
            "a frontier colony governor",
        ),
        threats=(
            "rogue maintenance drones operating on corrupted security protocols",
            "periodic solar radiation surges frying unshielded circuits",
            "hull breaches venting precious oxygen into the void",
            "a parasitic crystalline organism spreading through power conduits",
            "orbital debris fields tearing through outer docking bays",
        ),
        objectives=(
            "restore main reactor power and reboot the distress beacon",
            "extract the uncorrupted black-box core from the bridge",
            "rescue the cryo-pods before orbit decays into the gas giant",
            "purge the rogue AI subroutine from the defense mainframe",
            "stabilize the containment field around the unstable antimatter cell",
        ),
        challenges=(
            "Navigate flooded zero-gravity corridors using magnetic tether boots.",
            "Reroute auxiliary power junctions before life-support drops to zero.",
            "Sneak past laser-sweeping sentry turrets in the cargo spine.",
            "Patch a whistling hull fracture under a ninety-second pressure timer.",
            "Decrypt air-gapped terminal logs while drones close in.",
            "Pilot an escape pod manually through a dense meteor belt.",
        ),
        twists=(
            "the distress signal was a lure broadcast by an experimental AI.",
            "radiation surges knock out comms every three minutes, isolating the squad.",
            "the cargo bay holds a live specimen that must not reach the colony.",
        ),
        bonus_rewards=(
            "Mag-Lock Thruster Boots",
            "Encrypted Star-Chart Matrix",
            "Plasma Cutter Mk. IV",
            "Quantum Shield Emitter",
            "Frontier Guild Docking License",
        ),
    ),
}


class QuestGenerator:
    """Procedural quest generator with difficulty scaling and repeat avoidance."""

    def __init__(self) -> None:
        """Initialize the generator with consecutive-repeat tracking."""
        self._last_titles: dict[tuple[str, int], str] = {}

    def generate(
        self,
        theme: str,
        difficulty: int,
        rng: random.Random | None = None,
    ) -> Quest:
        """Generate a structured quest for the given theme and difficulty."""
        canonical_theme = self._normalize_theme(theme)
        if isinstance(difficulty, bool) or not isinstance(difficulty, int) or not (1 <= difficulty <= 5):
            raise ValueError("Difficulty must be an integer between 1 and 5.")

        rand = rng if rng is not None else random.Random()
        content = THEME_CONTENT[canonical_theme]
        profile = DIFFICULTY_PROFILES[difficulty]

        title = self._pick_unique_title(canonical_theme, difficulty, content, rand)
        location = rand.choice(content.locations)
        quest_giver = rand.choice(content.quest_givers)
        threat = rand.choice(content.threats)
        base_objective = rand.choice(content.objectives)
        challenges = rand.sample(content.challenges, k=profile.challenge_count)
        bonus_item = rand.choice(content.bonus_rewards)
        gold_amount = rand.randint(profile.gold_min, profile.gold_max)

        objective = self._build_objective(base_objective, profile)
        description = self._build_description(
            quest_giver=quest_giver,
            location=location,
            threat=threat,
            profile=profile,
            twists=content.twists,
            rand=rand,
        )
        reward = self._build_reward(gold_amount, bonus_item, difficulty)

        return Quest(
            id=uuid4().hex[:12],
            title=title,
            theme=canonical_theme,
            difficulty=difficulty,
            difficulty_label=profile.label,
            description=description,
            objective=objective,
            challenges=challenges,
            reward=reward,
            created_at=datetime.now(timezone.utc),
        )

    @staticmethod
    def _normalize_theme(theme: str) -> QuestTheme:
        """Validate and return the canonical QuestTheme name."""
        if not isinstance(theme, str) or not theme.strip():
            raise ValueError("Theme cannot be empty or whitespace only.")
        canonical = THEME_LOOKUP.get(theme.strip().lower())
        if canonical is None:
            raise ValueError(f"Unsupported theme: {theme}")
        return canonical  # type: ignore[return-value]

    def _pick_unique_title(
        self,
        theme: QuestTheme,
        difficulty: int,
        content: ThemeContent,
        rand: random.Random,
    ) -> str:
        """Generate a title that differs from the previous quest for this key."""
        key = (theme, difficulty)
        last_title = self._last_titles.get(key)

        for _ in range(10):
            adj = rand.choice(content.title_adjectives)
            noun = rand.choice(content.title_nouns)
            epithet = rand.choice(content.title_epithets)
            candidate = f"{adj} {noun} of {epithet}"
            if candidate != last_title:
                self._last_titles[key] = candidate
                return candidate

        # Fallback if random retries collide
        self._last_titles[key] = candidate
        return candidate

    @staticmethod
    def _build_objective(base_objective: str, profile: DifficultyProfile) -> str:
        """Format the primary objective with difficulty-appropriate stakes."""
        capitalized = base_objective[0].upper() + base_objective[1:]
        return f"{capitalized}{profile.objective_modifier}."

    @staticmethod
    def _build_description(
        quest_giver: str,
        location: str,
        threat: str,
        profile: DifficultyProfile,
        twists: tuple[str, ...],
        rand: random.Random,
    ) -> str:
        """Compose a cohesive narrative description scaled by difficulty."""
        giver_intro = quest_giver[0].upper() + quest_giver[1:]
        base_story = (
            f"{giver_intro} seeks capable adventurers to venture into {location}. "
            f"Recent reports warn of {threat}, leaving the region on edge."
        )

        if not profile.include_twist:
            return base_story

        twist = rand.choice(twists)
        return f"{base_story} {profile.twist_prefix}{twist[0].upper() + twist[1:]}"

    @staticmethod
    def _build_reward(gold_amount: int, bonus_item: str, difficulty: int) -> str:
        """Format gold and item rewards proportional to quest difficulty."""
        if difficulty == 1:
            return f"{gold_amount} Gold Coins & Local Provisions"
        if difficulty <= 3:
            return f"{gold_amount} Gold Coins + {bonus_item}"
        return f"{gold_amount} Gold Coins, {bonus_item}, and Regional Renown"


default_generator = QuestGenerator()


def generate_quest(theme: str, difficulty: int) -> Quest:
    """Generate a quest using the shared default QuestGenerator instance."""
    return default_generator.generate(theme=theme, difficulty=difficulty)
