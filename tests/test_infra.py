from infra.save_adapter import InMemoryAdapter
from patterns.facade import QuestForgeAPI

def test_save_and_load_round_trip():
    # ARRANGE: Inject the InMemoryAdapter instead of a real FileAdapter
    api = QuestForgeAPI(InMemoryAdapter()) 
    
    # ACT: Create a game and save it
    api.new_game([("warrior", "Hero")])
    api.save()
    
    # Simulate the game crashing/restarting by wiping the party memory
    api.manager.party = []   
    
    # ACT: Load the state back from our InMemoryAdapter
    api.load() 
    
    # ASSERT: Verify the loaded data matches what we saved
    assert api.manager.party[0].name == "Hero" 