#include <drogon/HttpController.h>
#include <fstream>

using namespace drogon;

class PricingController : public HttpController<PricingController> {
public:
    METHOD_LIST_BEGIN
    ADD_METHOD_TO(PricingController::list_prices, "/api/pricing", Get);
    ADD_METHOD_TO(PricingController::create_quote, "/api/quotes", Post, "AuthFilter");
    ADD_METHOD_TO(PricingController::delete_price, "/api/pricing/{id}", Delete, "AuthFilter");
    ADD_METHOD_TO(PricingController::archive_quote, "/api/quotes/archive", Post);
    ADD_METHOD_TO(PricingController::export_quotes, "/api/quotes/export", Post, "AuthFilter");
    METHOD_LIST_END

    // List the current price book.
    void list_prices(const HttpRequestPtr& req, std::function<void(const HttpResponsePtr&)>&& callback) {
        auto rows = load_prices();
        callback(HttpResponse::newHttpJsonResponse(rows));
    }

    // Create a quote for a customer.
    void create_quote(const HttpRequestPtr& req, std::function<void(const HttpResponsePtr&)>&& callback) {
        auto customer = req->getParameter("customer");
        save_quote(customer);
        callback(HttpResponse::newHttpResponse());
    }

    void delete_price(const HttpRequestPtr& req, std::function<void(const HttpResponsePtr&)>&& callback) {
        auto id = req->getParameter("id");
        remove_price(id);
        callback(HttpResponse::newHttpResponse());
    }

    void archive_quote(const HttpRequestPtr& req, std::function<void(const HttpResponsePtr&)>&& callback) {
        auto customer = req->getParameter("customer");
        update_archive(customer);
        callback(HttpResponse::newHttpResponse());
    }

    void export_quotes(const HttpRequestPtr& req, std::function<void(const HttpResponsePtr&)>&& callback) {
        run_export();
        callback(HttpResponse::newHttpResponse());
    }

private:
    Json::Value load_prices() {
        auto db = app().getDbClient();
        return db->execSqlSync("SELECT id, price FROM prices ORDER BY id");
    }

    void save_quote(const std::string& customer) {
        auto db = app().getDbClient();
        db->execSqlSync("INSERT INTO quotes(customer) VALUES($1)", customer);
    }

    void remove_price(const std::string& id) {
        auto db = app().getDbClient();
        db->execSqlSync("DELETE FROM prices WHERE id=$1", id);
    }

    void update_archive(const std::string& customer) {
        std::ofstream out("/var/log/quotes.log", std::ios::app);
        out << customer << "\n";
    }

    void run_export() {
        system("gzip -f /var/log/quotes.log");
    }
};
