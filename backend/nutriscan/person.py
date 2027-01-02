"""What the AI and the food rules need to know about a person."""
from accounts.models import UserProfile

DEFAULT_CALORIES = 2000


class Person:
    def __init__(self, user):
        self.user = user
        self.profile = UserProfile.objects.filter(user=user).first() or UserProfile(user=user)
        self.allergies = list(user.allergies.values_list('allergen', flat=True))
        self.restrictions = list(user.restrictions.values_list('restriction', flat=True))
        self.calorie_target = self.profile.daily_calorie_target or DEFAULT_CALORIES

    @property
    def conditions(self):
        p = self.profile
        found = []
        if p.has_diabetes:
            found.append('diabetes: low glycaemic food, little sugar')
        if p.has_hypertension:
            found.append('high blood pressure: little salt')
        if p.has_cholesterol:
            found.append('high cholesterol: little saturated fat')
        return found

    def describe(self):
        """No name, age or weight: the AI gets only what changes the food."""
        from nutriscan.ai_service import sanitize_user_input
        goal = {'lose': 'lose weight slowly', 'gain': 'gain muscle'}.get(self.profile.goal, 'keep their weight')
        lines = [
            f'- Goal: {goal}, about {self.calorie_target} kcal a day',
            f"- Allergic to (never use, in any form): {', '.join(a.replace('_', ' ') for a in self.allergies) or 'nothing'}",
            f"- Diet (always follow): {', '.join(r.replace('_', ' ') for r in self.restrictions) or 'no rules'}",
            f"- Health: {'; '.join(self.conditions) or 'nothing to consider'}",
            f"- Likes: {sanitize_user_input(self.profile.meal_preference) or 'not said'}",
        ]
        return '\n'.join(lines)
