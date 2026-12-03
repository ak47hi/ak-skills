// Retries a flaky call with exponential backoff, capped. Run: kotlinc Retry.kt -include-runtime -d retry.jar && java -jar retry.jar

data class Attempt(val number: Int, val waitMs: Long, val ok: Boolean)

fun backoffMs(attempt: Int, baseMs: Long = 100, capMs: Long = 1_000): Long =
    minOf(capMs, baseMs shl (attempt - 1))

fun <T> retry(maxAttempts: Int, call: (Int) -> T?): Pair<T?, List<Attempt>> {
    val log = mutableListOf<Attempt>()
    for (n in 1..maxAttempts) {
        val result = call(n)
        if (result != null) {
            log += Attempt(n, 0, true)
            return result to log
        }
        val wait = backoffMs(n)
        log += Attempt(n, wait, false)
    }
    return null to log
}

fun main() {
    // The fake call fails twice, then answers: no real waiting, no network.
    val (value, log) = retry(5) { n -> if (n < 3) null else "200 OK" }
    println("$value after ${log.size} attempts: $log")
}
