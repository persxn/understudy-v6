import java.util.ArrayList;
import java.util.List;

public class Average {

    public static void main(String[] args) {
        List<Integer> ids = new ArrayList<>();
        for (int id = 1; id <= 600; id++) {
            ids.add(id);
        }

        int allComparisons = 0;
        for (int wanted = 1; wanted <= 600; wanted++) {
            for (int id : ids) {
                allComparisons++;
                if (id == wanted) {
                    break;
                }
            }
        }
        System.out.println("Looked up " + ids.size() + " ids, one after another");
        System.out.println("All comparisons together: " + allComparisons);
        System.out.println("Average per lookup: " + (double) allComparisons / ids.size());
    }
}
