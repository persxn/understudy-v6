public class DoubleEquals {

    public static void main(String[] args) throws Exception {
        String stored = Fingerprint.hash("idli123");
        String typed = Fingerprint.hash("idli123");
        System.out.println("equals: " + stored.equals(typed));
        System.out.println("==:     " + (stored == typed));
    }
}
