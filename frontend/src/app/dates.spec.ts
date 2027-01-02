import { daysUntil, expiryText, inDays, isoDay, mealForNow } from './dates';
import { guessCategory } from './shared/guess-category';

describe('dates', () => {
  it('uses the date on this phone, also just after midnight', () => {
    expect(isoDay(new Date(2027, 0, 2, 0, 5))).toBe('2027-01-02');
    expect(isoDay(new Date(2027, 11, 31, 23, 55))).toBe('2027-12-31');
  });

  it('describes when food should be used', () => {
    expect([-3, -1, 0, 1, 3].map(d => expiryText(inDays(d))))
      .toEqual(['Expired 3 days ago', 'Expired yesterday', 'Use today', 'Use by tomorrow', 'Use within 3 days']);
    expect(daysUntil(inDays(40))).toBe(40);
  });

  it('picks the meal for the hour', () => {
    expect([8, 13, 17, 20, 1].map(mealForNow)).toEqual(['breakfast', 'lunch', 'snack', 'dinner', 'snack']);
  });
});

describe('guessCategory', () => {
  it('knows common food', () => {
    expect(['Potato', 'Brown rice', 'Eggs', 'Eggplant', 'Curd', 'Peanut butter', 'Green chillies', 'Bananas', 'Thing'].map(guessCategory))
      .toEqual(['vegetable', 'grain', 'eggs', 'vegetable', 'milk', 'nuts', 'vegetable', 'fruit', 'other']);
  });
});
