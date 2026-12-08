from patterns.creational import CharacterFactory
from patterns.strategy import AggressiveAI
from domain.classes import Warrior
from patterns.command import CommandHistory, AttackCommand

def test_factory_creates_correct_type():
    # ACT: Ask factory for a "mage"
    unit = CharacterFactory.create("mage", "Test") 
    # ASSERT: Verify it actually returned a Mage object
    assert type(unit).__name__ == "Mage"           

def test_aggressive_ai_targets_lowest_health():
    weak = Warrior("Weak"); weak.take_damage(100)
    strong = Warrior("Strong")
    
    # ACT: Pass BOTH allies and enemies, matching your method signature!
    # (Assuming your signature is choose_target(self, allies, enemies))
    target = AggressiveAI().choose_target(allies=[], enemies=[weak, strong])
    
    assert target is weak           
    
def test_command_history_undo():
    hero = Warrior("Hero")
    enemy = Warrior("Enemy")
    
    history = CommandHistory()
    
    # ACT: Execute an attack command
    attack_cmd = AttackCommand(hero, enemy)
    history.run(attack_cmd)
    
    # ASSERT: Enemy took damage
    assert enemy.health == 102     
    
    # ACT: Undo the last command
    history.undo_last()
    
    # ASSERT: Enemy's health is restored
    assert enemy.health == 120            

