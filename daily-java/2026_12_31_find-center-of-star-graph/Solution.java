/*
 * 1791. Find Center of Star Graph (Easy)
 * https://leetcode.com/problems/find-center-of-star-graph/
 * Date: 2026_12_31
 * AI-generated solution. Test it on LeetCode before relying on it.
 */
class Solution {
    /**
     * Finds the center node of a star graph.
     * Since the center node must be connected to all other nodes,
     * it must be present in every edge, including the first two edges.
     *
     * Time Complexity: O(1) - Only the first two edges are checked.
     * Space Complexity: O(1) - No extra space used.
     */
    public int findCenter(int[][] edges) {
        // The center must appear in both edges[0] and edges[1]
        if (edges[0][0] == edges[1][0] || edges[0][0] == edges[1][1]) {
            return edges[0][0];
        }
        return edges[0][1];
    }
}
