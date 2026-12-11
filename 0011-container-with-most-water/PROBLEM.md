# 11. Container With Most Water

`Medium` `#arrays-and-strings` `#two-pointers`

Given an integer array `height` of length `n`, picture `n` vertical lines: line `i` stands at `x = i` and reaches from `0` up to `height[i]`. Any two lines, together with the x-axis, form a container. The container cannot be tilted, so the water level is set by the shorter of the two lines, and lines `i < j` hold `min(height[i], height[j]) * (j - i)` units of water. Return the largest amount of water a container can hold.

**Example 1:**

```text
Input: height = [2,6,3,5,1,4]
Output: 16
Explanation: Lines 1 and 5 have heights 6 and 4, so the water level is 4 and the width is 5 - 1 = 4, giving 4 * 4 = 16. The widest container, lines 0 and 5, only holds 2 * 5 = 10.
```

**Example 2:**

```text
Input: height = [9,2]
Output: 2
Explanation: With only two lines there is one container: the shorter line caps the level at 2, and the width is 1.
```

**Example 3:**

```text
Input: height = [0,7,0]
Output: 0
Explanation: Every pair of lines includes a line of height 0, so no container holds any water.
```

**Constraints:**

- `n == height.length`
- `2 <= n <= 10^5`
- `0 <= height[i] <= 10^4`

<details>
<summary>Hint 1</summary>

Checking every pair costs O(n^2). Start from the widest container instead, the two outermost lines: any other container is narrower, so it can only win with a higher water level.
</details>

<details>
<summary>Hint 2</summary>

Moving the taller line inward can never help: the level is still capped by the shorter line, and the width shrinks. So the shorter line has already given its best container, and you can discard it.
</details>
