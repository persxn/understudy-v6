import java.lang.reflect.Constructor;

public class MiniContainer {
    static Class<?>[] components = { MenuService.class, ExamWeekPrices.class, NormalPrices.class };
    static Object[] made = new Object[10];
    static int count = 0;

    static Object get(Class<?> wanted) throws Exception {
        for (int i = 0; i < count; i++) {
            if (wanted.isInstance(made[i])) {
                return made[i];
            }
        }
        for (Class<?> c : components) {
            if (wanted.isAssignableFrom(c)) {
                Constructor<?> k = c.getDeclaredConstructors()[0];
                Class<?>[] needs = k.getParameterTypes();
                Object[] parts = new Object[needs.length];
                for (int j = 0; j < needs.length; j++) {
                    parts[j] = get(needs[j]);
                }
                Object obj = k.newInstance(parts);
                made[count] = obj;
                count++;
                System.out.println("made " + c.getSimpleName());
                return obj;
            }
        }
        throw new Exception("No component for " + wanted.getSimpleName());
    }

    public static void main(String[] args) throws Exception {
        MenuService menu = (MenuService) get(MenuService.class);
        menu.print();
        MenuService again = (MenuService) get(MenuService.class);
        System.out.println("Same object both times? " + (menu == again));
    }
}

class MenuService {
    private Prices prices;

    MenuService(Prices prices) {
        this.prices = prices;
    }

    void print() {
        String[] dishes = { "Idli", "Dosa", "Vada" };
        for (String d : dishes) {
            System.out.println(d + ": " + prices.priceOf(d));
        }
    }
}

interface Prices {
    int priceOf(String dish);
}

class NormalPrices implements Prices {
    public int priceOf(String dish) {
        if (dish.equals("Idli")) return 30;
        if (dish.equals("Dosa")) return 40;
        return 25;
    }
}

class ExamWeekPrices implements Prices {
    public int priceOf(String dish) {
        if (dish.equals("Idli")) return 25;
        if (dish.equals("Dosa")) return 35;
        return 20;
    }
}
