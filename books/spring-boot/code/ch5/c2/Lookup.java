import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

public class Lookup {

    record Receipt(int id, String student, int total) {
    }

    public static void main(String[] args) {
        List<Receipt> list = new ArrayList<>();
        Map<Integer, Receipt> map = new HashMap<>();
        for (int id = 1; id <= 600; id++) {
            Receipt receipt = new Receipt(id, "Student" + id, 30);
            list.add(receipt);
            map.put(id, receipt);
        }

        int wanted = 600;
        int comparisons = 0;
        Receipt found = null;
        for (Receipt receipt : list) {
            comparisons++;
            if (receipt.id() == wanted) {
                found = receipt;
                break;
            }
        }
        System.out.println("List: " + found + " after " + comparisons + " comparisons");
        System.out.println("Map:  " + map.get(wanted) + " with one get");
        System.out.println("Map, id 9999: " + map.get(9999));
    }
}
