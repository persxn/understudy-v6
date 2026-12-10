import org.springframework.security.crypto.bcrypt.BCryptPasswordEncoder;
import org.springframework.security.crypto.password.PasswordEncoder;

public class BcryptDemo {

    public static void main(String[] args) {
        PasswordEncoder encoder = new BCryptPasswordEncoder();
        String first = encoder.encode("idli123");
        String second = encoder.encode("idli123");
        System.out.println(first);
        System.out.println(second);
        System.out.println("same text? " + first.equals(second));
        System.out.println("matches the first:  " + encoder.matches("idli123", first));
        System.out.println("matches the second: " + encoder.matches("idli123", second));
        System.out.println("wrong password:     " + encoder.matches("idli124", first));

        for (int cost = 6; cost <= 12; cost++) {
            PasswordEncoder timed = new BCryptPasswordEncoder(cost);
            long start = System.currentTimeMillis();
            timed.encode("idli123");
            long took = System.currentTimeMillis() - start;
            System.out.println("cost " + cost + ": " + took + " ms");
        }
    }
}
