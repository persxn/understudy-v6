import java.time.LocalTime;

public class OpeningRule {

    static boolean isOpen(LocalTime now, LocalTime opens, LocalTime closes) {
        return now.isAfter(opens) && now.isBefore(closes);
    }
}
