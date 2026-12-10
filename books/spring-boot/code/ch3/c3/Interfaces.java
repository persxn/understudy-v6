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
