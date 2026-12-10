import java.lang.annotation.Retention;
import java.lang.annotation.RetentionPolicy;
import java.lang.reflect.Method;

public class Scan {
    public static void main(String[] args) throws Exception {
        Method[] methods = Pages.class.getDeclaredMethods();
        for (Method m : methods) {
            Route r = m.getAnnotation(Route.class);
            if (r != null) {
                System.out.println(r.value() + "  ->  " + m.getName() + "()");
            } else {
                System.out.println("(no label)  " + m.getName() + "()");
            }
        }
    }
}

@Retention(RetentionPolicy.RUNTIME)
@interface Route {
    String value();
}

class Pages {
    @Route("/")
    static String home() {
        return "Welcome to Lunchbox! Try /menu\n";
    }

    @Route("/menu")
    static String menu() {
        return "Idli ₹30\nDosa ₹40\nVada ₹25\n";
    }

    static String secretRecipe() {
        return "Not a page.\n";
    }
}
