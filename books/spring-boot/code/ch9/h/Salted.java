public class Salted {

    static String store(String salt, String password) throws Exception {
        return salt + ":" + Fingerprint.hash(salt + password);
    }

    static boolean matches(String stored, String typed) throws Exception {
        String salt = stored.split(":")[0];
        return store(salt, typed).equals(stored);
    }

    public static void main(String[] args) throws Exception {
        String asha = store("q8z2", "idli123");
        String ravi = store("k3x9", "idli123");
        System.out.println("asha: " + asha);
        System.out.println("ravi: " + ravi);
        System.out.println("same stored text? " + asha.equals(ravi));
        System.out.println("asha types idli123: " + matches(asha, "idli123"));
        System.out.println("asha types idli124: " + matches(asha, "idli124"));

        // The thief's ready-made fingerprint of idli123 no longer appears in either row.
        String ready = Fingerprint.hash("idli123");
        System.out.println("ready-made fingerprint in asha's row? " + asha.contains(ready));
        System.out.println("ready-made fingerprint in ravi's row? " + ravi.contains(ready));

        // The thief must now guess again for each row, using that row's salt.
        String[] common = { "123456", "password", "qwerty", "idli123", "dosa2024" };
        String[] rows = { asha, ravi };
        int made = 0;
        for (String row : rows) {
            for (String word : common) {
                made++;
                if (matches(row, word)) {
                    System.out.println("cracked " + row.split(":")[0] + " with " + word);
                }
            }
        }
        System.out.println("fingerprints the thief made for 2 rows: " + made);
    }
}
