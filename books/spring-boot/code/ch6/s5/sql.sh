java -cp "target/tools/*" org.h2.tools.Shell -url "jdbc:h2:./target/$1" -user sa -sql "$2"
