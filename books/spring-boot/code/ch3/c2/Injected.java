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
