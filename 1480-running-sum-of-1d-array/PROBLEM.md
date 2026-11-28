# 1480. Running Sum of 1d Array

`Easy` `#arrays-and-strings` `#prefix-sum`

Given an integer array `nums`, return its running sum: an array of the same length where `runningSum[i] = nums[0] + nums[1] + ... + nums[i]`.

**Example 1:**

```text
Input: nums = [1,2,3,4]
Output: [1,3,6,10]
Explanation: The running sum is [1, 1+2, 1+2+3, 1+2+3+4].
```

**Example 2:**

```text
Input: nums = [7]
Output: [7]
Explanation: A single element is its own running sum.
```

**Example 3:**

```text
Input: nums = [3,-5,0,2,-1]
Output: [3,-2,-2,0,-1]
Explanation: Values can be negative or zero, so the running sum can go down as well as up.
```

**Constraints:**

- `1 <= nums.length <= 1000`
- `-10^6 <= nums[i] <= 10^6`

<details>
<summary>Hint 1</summary>

`runningSum[i]` only needs `runningSum[i - 1]` and `nums[i]`. Recomputing every prefix from scratch repeats almost all of the work.
</details>

<details>
<summary>Hint 2</summary>

Under the constraints `|runningSum[i]| <= 10^9`, which fits even in a 32-bit integer.
</details>
