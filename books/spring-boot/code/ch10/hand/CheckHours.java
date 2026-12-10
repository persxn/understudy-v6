import java.time.LocalTime;

public class CheckHours {
    static int passed = 0;
    static int failed = 0;

    static void check(String question, boolean expected, boolean actual) {
        if (expected == actual) {
            passed++;
            System.out.println("PASS  " + question);
        } else {
            failed++;
            System.out.println("FAIL  " + question + ": expected " + expected + ", got " + actual);
        }
    }

    public static void main(String[] args) {
        LocalTime opens = LocalTime.of(12, 40);
        LocalTime closes = LocalTime.of(13, 0);

        check("open at 12:50", true, OpeningRule.isOpen(LocalTime.of(12, 50), opens, closes));
        check("closed at 12:00", false, OpeningRule.isOpen(LocalTime.of(12, 0), opens, closes));
        check("closed at 13:30", false, OpeningRule.isOpen(LocalTime.of(13, 30), opens, closes));
        check("open at 12:40, the first minute", true, OpeningRule.isOpen(LocalTime.of(12, 40), opens, closes));
        check("closed at 13:00, the closing time", false, OpeningRule.isOpen(LocalTime.of(13, 0), opens, closes));

        System.out.println(passed + " passed, " + failed + " failed");
        System.exit(failed);
    }
}
