from domain.character import Character


class CharacterBuff(Character):
    """Base decorator: wraps a Character and delegates by default."""
    def __init__(self, wrapped: Character):
        # We don't call super().__init__ because we are wrapping, not subclassing the state
        self._wrapped = wrapped


    def __getattr__(self, name):
        # Delegate any attribute/method not explicitly overridden to the wrapped object
        return getattr(self._wrapped, name)


    @property
    def attack_power(self):
        return self._wrapped.attack_power
    
    @property
    def defense(self):
        return self._wrapped.defense


    def special_ability(self, target):
        return self._wrapped.special_ability(target)
    
    def take_damage(self, amount):
        return self._wrapped.take_damage(amount)
    
    def heal(self, amount): 
        return self._wrapped.heal(amount)
    
    def add_defense(self, amount): 
        return self._wrapped.add_defense(amount)



class RageBuff(CharacterBuff):
    @property
    def attack_power(self):
        # Apply the 50% increase to whatever the underlying attack power is
        return int(self._wrapped.attack_power * 1.5)


    def __repr__(self):
        return f"Raging({self._wrapped.name})"



class PoisonDebuff(CharacterBuff):
    def __init__(self, wrapped: Character, damage_per_turn: int = 5):
        super().__init__(wrapped)
        self.damage_per_turn = damage_per_turn


    def tick(self) -> str:
        self._wrapped.take_damage(self.damage_per_turn)
        return f"{self._wrapped.name} takes {self.damage_per_turn} poison damage!"


class ShieldBuff(CharacterBuff):

    def __init__(self, wrapped, charges=1):
        super().__init__(wrapped)
        self.charges = charges

    @property
    def defense(self):
        return self._wrapped.defense + self.charges
    
    
    def take_damage(self, amount):
        if self.charges > 0:
            self.charges -= 1
            return f"{self.name}'s shield blocks the attack!"
        return super().take_damage(amount)