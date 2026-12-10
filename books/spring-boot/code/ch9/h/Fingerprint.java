import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.HexFormat;

public class Fingerprint {

    static String hash(String text) throws Exception {
        MessageDigest digest = MessageDigest.getInstance("SHA-256");
        byte[] bytes = digest.digest(text.getBytes(StandardCharsets.UTF_8));
        return HexFormat.of().formatHex(bytes);
    }

    public static void main(String[] args) throws Exception {
        System.out.println("idli123 -> " + hash("idli123"));
        System.out.println("idli123 -> " + hash("idli123"));
        System.out.println("idli124 -> " + hash("idli124"));
        System.out.println("Idli123 -> " + hash("Idli123"));
        System.out.println("length of the first fingerprint: " + hash("idli123").length());
        System.out.println("length of the fingerprint of a whole sentence: "
                + hash("Orders close when the break ends, so please be quick.").length());
    }
}
