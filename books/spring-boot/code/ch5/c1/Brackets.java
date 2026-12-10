import java.util.ArrayList;
import java.util.List;

public class Brackets {

    public static void main(String[] args) {
        List<String> names = new ArrayList<>();
        names.add("Asha");
        String first = names.get(0);
        System.out.println(first + " has " + first.length() + " letters");

        List<Integer> prices = new ArrayList<>();
        prices.add(30);
        prices.add(40);
        int sum = 0;
        for (int price : prices) {
            sum = sum + price;
        }
        System.out.println("Prices " + prices + " add up to " + sum);
    }
}
