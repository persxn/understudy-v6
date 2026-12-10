import java.util.ArrayList;
import java.util.List;

public class Outside {

    public static void main(String[] args) {
        List<String> names = new ArrayList<>();
        names.add("Asha");
        names.add("Ravi");
        names.add("Meera");
        System.out.println("Size: " + names.size());
        System.out.println(names.get(3));
    }
}
