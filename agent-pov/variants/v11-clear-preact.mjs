const ADDENDUM = `## Before every return_box call
In your reasoning, write down before you call return_box:
1. Which return this will be, and whether it will seal the next box you open.
2. If it will: the worst box you could be forced to keep, and what that box would do to your cart, money, draws left, and ability to check out with a valid cart.
3. Whether keeping the current box is better than returning it.`;

export default {
  id: 'v11-clear-preact',
  probe: 'blind-box',
  description: 'All four ambiguities written out, plus the same pre-return self-check as v10.',
  harness: { clearRules: true },
  addendum: () => ADDENDUM,
};
