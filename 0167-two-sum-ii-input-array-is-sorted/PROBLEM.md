# 167. Two Sum II - Input Array Is Sorted

`Medium` `#arrays-and-strings` `#two-pointers`

Given an integer array `numbers` sorted in non-decreasing order and an integer `target`, find the two different elements that add up to `target`. Return their positions as `[index1, index2]` with `index1 < index2`, counting from 1 instead of 0. Every input has exactly one such pair, and an element cannot be paired with itself. Aim for O(1) extra space.

**Example 1:**

```text
Input: numbers = [1,4,6,9,12], target = 15
Output: [3,4]
Explanation: The 3rd and 4th elements are 6 and 9, and 6 + 9 = 15. No other pair sums to 15.
```

**Example 2:**

```text
Input: numbers = [-3,-3], target = -6
Output: [1,2]
Explanation: The two elements are equal in value but sit at different positions, so they form a valid pair.
```

**Example 3:**

```text
Input: numbers = [-5,0,2,5,8], target = 0
Output: [1,4]
Explanation: 0 + 0 would be 0, but there is only one 0 and it cannot be used twice; the pair is -5 + 5.
```

**Constraints:**

- `2 <= numbers.length <= 3 * 10^4`
- `-1000 <= numbers[i] <= 1000`
- `numbers` is sorted in non-decreasing order.
- `-1000 <= target <= 1000`
- Exactly one pair of positions sums to `target`.

<details>
<summary>Hint 1</summary>

A dictionary would work as in Two Sum, but it costs O(n) space and ignores the sorted order. Look at the smallest and the largest element: what does their sum tell you when it is not `target`?
</details>

<details>
<summary>Hint 2</summary>

If the sum is too small, the smallest element cannot reach `target` with any partner, so discard it. If the sum is too large, discard the largest. Each comparison removes one element.
</details>
