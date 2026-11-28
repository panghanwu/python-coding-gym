# 1. Two Sum

`Easy` `#hashing` `#checking-for-existence`

Given an integer array `nums` and an integer `target`, return the indices of the two different elements that add up to `target`. Every input has exactly one such pair, and an element cannot be paired with itself. The two indices may be returned in either order.

**Example 1:**

```text
Input: nums = [4,9,1,6], target = 7
Output: [2,3]
Explanation: nums[2] + nums[3] = 1 + 6 = 7, and no other pair sums to 7.
```

**Example 2:**

```text
Input: nums = [5,5], target = 10
Output: [0,1]
Explanation: The two elements are equal in value but sit at different indices, so they form a valid pair.
```

**Example 3:**

```text
Input: nums = [3,1,5], target = 6
Output: [1,2]
Explanation: 3 + 3 would be 6, but there is only one 3 and it cannot be used twice; the pair is 1 + 5.
```

**Constraints:**

- `2 <= nums.length <= 10^4`
- `-10^9 <= nums[i] <= 10^9`
- `-10^9 <= target <= 10^9`
- Exactly one pair of indices sums to `target`.

<details>
<summary>Hint 1</summary>

Checking every pair works but costs O(n^2). Fix one element `nums[i]`: the value its partner must have is already determined.
</details>

<details>
<summary>Hint 2</summary>

A dictionary from value to index answers "have I already seen `target - nums[i]`?" in O(1). Look before you insert, and an element can never pair with itself.
</details>
