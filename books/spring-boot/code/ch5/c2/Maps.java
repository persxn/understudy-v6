import java.util.HashMap;
import java.util.Map;

public class Maps {

    public static void main(String[] args) {
        Map<String, Integer> prices = new HashMap<>();
        prices.put("Idli", 30);
        prices.put("Dosa", 40);
        prices.put("Vada", 25);
        System.out.println(prices);

        System.out.println("Dosa costs " + prices.get("Dosa"));
        System.out.println("Pizza costs " + prices.get("Pizza"));
        System.out.println("Has Vada? " + prices.containsKey("Vada"));

        prices.put("Dosa", 45);
        System.out.println("Dosa now costs " + prices.get("Dosa") + ", entries: " + prices.size());
    }
}
