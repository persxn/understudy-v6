import java.util.ArrayList;
import java.util.List;

public class Growing {

    public static void main(String[] args) {
        // An array never changes size. To add a fourth name, make a longer array and copy.
        String[] names = { "Asha", "Ravi", "Meera" };
        String[] longer = new String[names.length + 1];
        for (int i = 0; i < names.length; i++) {
            longer[i] = names[i];
        }
        longer[names.length] = "Kabir";
        System.out.println("Array: " + longer.length + " names, the last is " + longer[longer.length - 1]);

        // A list grows by itself.
        List<String> list = new ArrayList<>();
        list.add("Asha");
        list.add("Ravi");
        list.add("Meera");
        list.add("Kabir");
        System.out.println("List: " + list.size() + " names, the last is " + list.get(list.size() - 1));
        System.out.println(list);

        list.remove("Ravi");
        System.out.println("After remove: " + list + ", size " + list.size());
        for (String name : list) {
            System.out.println("Hello " + name);
        }
    }
}
