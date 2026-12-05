from patterns.facade import QuestForgeAPI
from infra.save_adapter import JsonFileAdapter

def run_checkpoint():
    print("="*60)
    print("LEVEL 15 CHECKPOINT: PERSISTENCE & SERIALIZATION")
    print("="*60)

    # ==========================================
    # PHASE 1: PLAY, DAMAGE, AND SAVE
    # ==========================================
    print("\n[PHASE 1] Starting a new game and taking damage...")
    
    # 1. Initialize the API with a JSON file adapter
    save_file = "questforge_save.json"
    api = QuestForgeAPI(save_adapter=JsonFileAdapter(save_file))
    
    # 2. Create a party of 3 characters (Notice we only pass strings!)
    api.new_game([
        ("Warrior", "Bram"),
        ("Mage", "Elara"),
        ("Rogue", "Shadow")
    ])
    
    # 3. Damage them slightly (simulating a battle round)
    api.manager.party[0].take_damage(20)  # Bram takes 20 damage
    api.manager.party[1].take_damage(35)  # Elara takes 35 damage
    api.manager.party[2].take_damage(15)  # Shadow takes 15 damage
    
    print("HP after taking damage:")
    for char in api.manager.party:
        print(f"  - {char.name}: {char.health} HP")

    # 4. Save the game to disk
    api.save()
    print(f"\n✅ Game saved to '{save_file}'!")

    # ==========================================
    # PHASE 2: SIMULATE QUITTING AND RELOADING
    # ==========================================
    print("\n" + "="*60)
    print("[PHASE 2] SIMULATING: Player quits and restarts the game...")
    print("="*60 + "\n")

    # 5. Create a BRAND NEW API instance (simulating a fresh script run)
    # Notice we DO NOT call new_game() here!
    loaded_api = QuestForgeAPI(save_adapter=JsonFileAdapter(save_file))
    
    # 6. Load the game from disk
    loaded_api.load()
    print("Game loaded from disk!\n")

    # ==========================================
    # PHASE 3: VERIFICATION
    # ==========================================
    print("Loaded HP:")
    for char in loaded_api.manager.party:
        print(f"  - {char.name}: {char.health} HP")

    print("\n--- VERIFICATION ---")
    match = True
    for i in range(3):
        original_hp = api.manager.party[i].health
        loaded_hp = loaded_api.manager.party[i].name # Wait, we want HP!
        loaded_hp = loaded_api.manager.party[i].health
        
        if original_hp == loaded_hp:
            print(f"✅ {loaded_api.manager.party[i].name}: {loaded_hp} HP (Matches original)")
        else:
            print(f"❌ {loaded_api.manager.party[i].name}: {loaded_hp} HP (Expected {original_hp})")
            match = False
            
    if match:
        print("\n🎉 CHECKPOINT PASSED: Live object graph perfectly restored from disk!")

if __name__ == "__main__":
    run_checkpoint()