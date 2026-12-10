import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.HexFormat;

public class Algorithms {

    public static void main(String[] args) throws Exception {
        String[] recipes = { "MD5", "SHA-1", "SHA-256", "SHA-512" };
        for (String recipe : recipes) {
            MessageDigest digest = MessageDigest.getInstance(recipe);
            byte[] bytes = digest.digest("idli123".getBytes(StandardCharsets.UTF_8));
            String result = HexFormat.of().formatHex(bytes);
            System.out.println(recipe + ": " + result.length() + " characters, starts " + result.substring(0, 12));
        }
    }
}
