import java.time.LocalTime;

public class OpeningRule {

    static boolean isOpen(LocalTime now, LocalTime opens, LocalTime closes) {
        return !now.isBefore(opens) && now.isBefore(closes);
    }
}
