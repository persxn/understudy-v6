"""Writes chapter 3's example programs (kept as a script so every variant is generated from one source)."""
import shutil
from pathlib import Path

HERE = Path(__file__).parent
BOOT1 = HERE.parent / "ch2" / "boot1"


def w(path, text):
    p = HERE / path
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text.lstrip("\n"), encoding="utf-8", newline="\n")


w("c1/Tight.java", r'''
public class Tight {
    public static void main(String[] args) {
        MenuService menu = new MenuService();
        menu.print();
    }
}

class MenuService {
    private NormalPrices prices = new NormalPrices();

    void print() {
        String[] dishes = { "Idli", "Dosa", "Vada" };
        for (String d : dishes) {
            System.out.println(d + ": " + prices.priceOf(d));
        }
    }
}

class NormalPrices {
    int priceOf(String dish) {
        if (dish.equals("Idli")) return 30;
        if (dish.equals("Dosa")) return 40;
        return 25;
    }
}
''')

w("c2/Injected.java", r'''
public class Injected {
    public static void main(String[] args) {
        NormalPrices prices = new NormalPrices();
        MenuService menu = new MenuService(prices);
        menu.print();
    }
}

class MenuService {
    private NormalPrices prices;

    MenuService(NormalPrices prices) {
        this.prices = prices;
    }

    void print() {
        String[] dishes = { "Idli", "Dosa", "Vada" };
        for (String d : dishes) {
            System.out.println(d + ": " + prices.priceOf(d));
        }
    }
}

class NormalPrices {
    int priceOf(String dish) {
        if (dish.equals("Idli")) return 30;
        if (dish.equals("Dosa")) return 40;
        return 25;
    }
}
''')

INTERFACES = r'''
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
'''

MENU = r'''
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
'''

w("c3/Interfaces.java", r'''
public class Interfaces {
    public static void main(String[] args) {
        MenuService normal = new MenuService(new NormalPrices());
        MenuService exam = new MenuService(new ExamWeekPrices());
        System.out.println("Normal week:");
        normal.print();
        System.out.println("Exam week:");
        exam.print();
    }
}
''' + MENU + INTERFACES)

CONTAINER = r'''
import java.lang.reflect.Constructor;

public class MiniContainer {
    static Class<?>[] components = { COMPONENTS };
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
'''

w("c4/MiniContainer.java", CONTAINER.replace("COMPONENTS", "MenuService.class, NormalPrices.class") + MENU + INTERFACES)
w("c4-two/MiniContainer.java", CONTAINER.replace("COMPONENTS", "MenuService.class, ExamWeekPrices.class, NormalPrices.class") + MENU + INTERFACES)
w("c4-missing/MiniContainer.java", CONTAINER.replace("COMPONENTS", "MenuService.class") + MENU + INTERFACES)
w("c4-cycle/MiniContainer.java", CONTAINER.replace("COMPONENTS", "MenuService.class, OrderService.class, NormalPrices.class") + r'''
class MenuService {
    private Prices prices;
    private OrderService orders;

    MenuService(Prices prices, OrderService orders) {
        this.prices = prices;
        this.orders = orders;
    }

    void print() {
        System.out.println("Idli: " + prices.priceOf("Idli"));
    }
}

class OrderService {
    private MenuService menu;

    OrderService(MenuService menu) {
        this.menu = menu;
    }
}
''' + INTERFACES)

# ---------------- Spring projects
PKG = "src/main/java/com/example/lunchbox/"

APP = r'''
package com.example.lunchbox;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.context.ConfigurableApplicationContext;

@SpringBootApplication
public class LunchboxApplication {

    public static void main(String[] args) {
        ConfigurableApplicationContext context = SpringApplication.run(LunchboxApplication.class, args);
        System.out.println("Beans in the container: " + context.getBeanDefinitionCount());
        MenuService a = context.getBean(MenuService.class);
        MenuService b = context.getBean(MenuService.class);
        System.out.println("Same MenuService both times? " + (a == b));
    }
}
'''

DISH = r'''
package com.example.lunchbox;

public class Dish {
    private String name;
    private int price;

    public Dish(String name, int price) {
        this.name = name;
        this.price = price;
    }

    public String getName() {
        return name;
    }

    public int getPrice() {
        return price;
    }
}
'''

PRICELIST = r'''
package com.example.lunchbox;

public interface PriceList {
    int priceOf(String dish);
}
'''

def normal(annot="@Component"):
    imp = "import org.springframework.stereotype.Component;\n" if "@Component" in annot else ""
    if "@Primary" in annot:
        imp += "import org.springframework.context.annotation.Primary;\n"
    head = (annot + "\n") if annot else ""
    return f'''
package com.example.lunchbox;

{imp}
{head}public class NormalPrices implements PriceList {{

    public int priceOf(String dish) {{
        if (dish.equals("Idli")) return 30;
        if (dish.equals("Dosa")) return 40;
        return 25;
    }}
}}
'''.replace("\n\n\n", "\n\n")

EXAM = r'''
package com.example.lunchbox;

import org.springframework.stereotype.Component;

@Component
public class ExamWeekPrices implements PriceList {

    public int priceOf(String dish) {
        if (dish.equals("Idli")) return 25;
        if (dish.equals("Dosa")) return 35;
        return 20;
    }
}
'''

SERVICE = r'''
package com.example.lunchbox;

import org.springframework.stereotype.Service;

@Service
public class MenuService {
    private final PriceList prices;

    public MenuService(PriceList prices) {
        this.prices = prices;
    }

    public Dish[] menu() {
        String[] names = { "Idli", "Dosa", "Vada" };
        Dish[] dishes = new Dish[names.length];
        for (int i = 0; i < names.length; i++) {
            dishes[i] = new Dish(names[i], prices.priceOf(names[i]));
        }
        return dishes;
    }
}
'''

SERVICE_CYCLE = SERVICE.replace("    private final PriceList prices;\n\n    public MenuService(PriceList prices) {\n        this.prices = prices;\n    }",
    "    private final PriceList prices;\n    private final OrderService orders;\n\n    public MenuService(PriceList prices, OrderService orders) {\n        this.prices = prices;\n        this.orders = orders;\n    }")

ORDER_CYCLE = r'''
package com.example.lunchbox;

import org.springframework.stereotype.Service;

@Service
public class OrderService {
    private final MenuService menu;

    public OrderService(MenuService menu) {
        this.menu = menu;
    }
}
'''

ORDER_FIXED = r'''
package com.example.lunchbox;

import org.springframework.stereotype.Service;

@Service
public class OrderService {
    private final PriceList prices;

    public OrderService(PriceList prices) {
        this.prices = prices;
    }

    public int total(String[] dishes) {
        int sum = 0;
        for (String d : dishes) {
            sum += prices.priceOf(d);
        }
        return sum;
    }
}
'''

CONTROLLER = r'''
package com.example.lunchbox;

import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
public class MenuController {
    private final MenuService menuService;

    public MenuController(MenuService menuService) {
        this.menuService = menuService;
    }

    @GetMapping("/menu")
    public Dish[] menu() {
        return menuService.menu();
    }
}
'''

def project(name, files):
    d = HERE / name
    if d.exists():
        shutil.rmtree(d)
    shutil.copytree(BOOT1, d, ignore=shutil.ignore_patterns("target", "HELP.md"))
    files = {"LunchboxApplication.java": APP, "Dish.java": DISH, "PriceList.java": PRICELIST,
             "MenuService.java": SERVICE, "MenuController.java": CONTROLLER, **files}
    for fname, text in files.items():
        if text is not None:
            w(f"{name}/{PKG}{fname}", text)


project("s1", {"NormalPrices.java": normal()})
project("s2-missing", {"NormalPrices.java": normal("")})
project("s3-two", {"NormalPrices.java": normal(), "ExamWeekPrices.java": EXAM})
project("s4-primary", {"NormalPrices.java": normal("@Component\n@Primary"), "ExamWeekPrices.java": EXAM})
project("s5-cycle", {"NormalPrices.java": normal(), "MenuService.java": SERVICE_CYCLE, "OrderService.java": ORDER_CYCLE})
project("s6-fixed", {"NormalPrices.java": normal(), "OrderService.java": ORDER_FIXED})
print("ch3 code written")
