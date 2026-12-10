import java.lang.reflect.RecordComponent;

public class Components {

    record OrderLine(String dish, int quantity) {
    }

    public static void main(String[] args) {
        for (RecordComponent c : OrderLine.class.getRecordComponents()) {
            System.out.println(c.getName() + " : " + c.getType().getSimpleName());
        }
    }
}
