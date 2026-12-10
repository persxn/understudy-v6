import java.security.MessageDigest;

public class BadName {

    public static void main(String[] args) throws Exception {
        MessageDigest digest = MessageDigest.getInstance("SHA-265");
        System.out.println("never printed: " + digest);
    }
}
