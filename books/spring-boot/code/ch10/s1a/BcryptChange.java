import org.springframework.security.crypto.bcrypt.BCryptPasswordEncoder;
import org.springframework.security.crypto.password.PasswordEncoder;

public class BcryptChange {

    public static void main(String[] args) {
        PasswordEncoder old = new BCryptPasswordEncoder(6);
        PasswordEncoder now = new BCryptPasswordEncoder(12);
        String stored = old.encode("idli123");
        System.out.println(stored);
        System.out.println("checked by an encoder with cost 12: " + now.matches("idli123", stored));
    }
}
