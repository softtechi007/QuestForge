from domain.classes import Warrior
from patterns.decorators import PoisonDebuff

def test_take_damage_clamps_at_zero():
    # ARRANGE: Set up the initial state
    hero = Warrior("Test")          
    # ACT: Perform the action we want to test
    hero.take_damage(9999)          
    # ASSERT: Verify the outcome (HP doesn't go below 0)
    assert hero.health == 0         
    # ASSERT: Verify secondary outcome (character is dead)
    assert hero.is_alive is False   

def test_heal_does_not_exceed_max_health():
    hero = Warrior("Test")
    # ARRANGE: Lower HP first so we can test healing
    hero.take_damage(50)            
    # ACT: Try to over-heal
    hero.heal(9999)                 
    # ASSERT: Verify it caps at the Warrior's max HP (120)
    assert hero.health == 120       

def test_poison_debuff_ticks_damage():
    # (Arrange): Create a Warrior. Note their starting HP (e.g., 100).
    hero = Warrior("Test")
    # ARRANGE: Wrap the hero in a PoisonDebuff
    poisoned_hero = PoisonDebuff(hero, damage_per_turn=10)
    # ACT: Call tick() to apply poison damage
    message = poisoned_hero.tick()  
    # ASSERT: Verify the hero took the correct amount of damage
    assert hero.health == 110       
    # ASSERT: Verify the returned message is correct
    assert message == "Test takes 10 poison damage!"