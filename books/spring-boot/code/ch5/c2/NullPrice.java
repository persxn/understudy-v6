import java.util.HashMap;
import java.util.Map;

public class NullPrice {

    public static void main(String[] args) {
        Map<String, Integer> prices = new HashMap<>();
        prices.put("Idli", 30);
        int idli = prices.get("Idli");
        System.out.println("Idli costs " + idli);
        int pizza = prices.get("Pizza");
        System.out.println("Pizza costs " + pizza);
    }
}
