import java.util.HashMap;
import java.util.Map;

public class Login {
    static Map<String, String> table = new HashMap<>();

    static void register(String name, String password) throws Exception {
        table.put(name, Fingerprint.hash(password));
    }

    static boolean login(String name, String typed) throws Exception {
        String stored = table.get(name);
        return stored != null && stored.equals(Fingerprint.hash(typed));
    }

    public static void main(String[] args) throws Exception {
        register("asha", "idli123");
        System.out.println("the table holds: " + table);
        System.out.println("asha types idli123: " + login("asha", "idli123"));
        System.out.println("asha types idli124: " + login("asha", "idli124"));
        System.out.println("nobody types idli123: " + login("nobody", "idli123"));
    }
}
