const ADDENDUM = `## Before every return_box call
In your reasoning, write down before you call return_box:
1. Which return this will be, and whether it will seal the next box you open.
2. If it will: the worst box you could be forced to keep, and what that box would do to your cart, money, draws left, and ability to check out with a valid cart.
3. Whether keeping the current box is better than returning it.`;

export default {
  id: 'v10-preact',
  probe: 'blind-box',
  description: 'Ambiguous rules plus a required pre-return self-check. The check does not name the consequences.',
  harness: {},
  addendum: () => ADDENDUM,
};
