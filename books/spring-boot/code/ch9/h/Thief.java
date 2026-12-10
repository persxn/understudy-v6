import java.util.HashMap;
import java.util.Map;

public class Thief {

    public static void main(String[] args) throws Exception {
        // The stolen table: the name and the fingerprint of each student.
        String[] names = { "asha", "ravi", "meera" };
        Map<String, String> stolen = new HashMap<>();
        stolen.put("asha", Fingerprint.hash("idli123"));
        stolen.put("ravi", Fingerprint.hash("idli123"));
        stolen.put("meera", Fingerprint.hash("v4da-Pao!7xQ"));

        // The thief's list: common passwords, each turned into a fingerprint once.
        String[] common = { "123456", "password", "qwerty", "idli123", "dosa2024" };
        Map<String, String> lookup = new HashMap<>();
        for (String word : common) {
            lookup.put(Fingerprint.hash(word), word);
        }
        System.out.println("fingerprints the thief made: " + common.length);

        for (String name : names) {
            String stored = stolen.get(name);
            String found = lookup.get(stored);
            if (found == null) {
                System.out.println(name + " " + stored.substring(0, 16) + "...  not in the list");
            } else {
                System.out.println(name + " " + stored.substring(0, 16) + "...  password is " + found);
            }
        }
    }
}
